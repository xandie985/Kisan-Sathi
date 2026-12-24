"""HTTP API and static front end. Run with: python app.py"""

import csv
import io
import json
import sqlite3
import threading
from collections.abc import Callable, Generator
from contextlib import closing
from datetime import date
from pathlib import Path
from typing import Annotated, Any, Literal

import uvicorn
from fastapi import Depends, FastAPI, File, Form, Header, Request, UploadFile
from fastapi import Path as PathParam
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import FileResponse, JSONResponse, Response, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field, TypeAdapter, ValidationError
from starlette.types import Receive, Scope, Send

from kisan_sathi import calendar, farm, ledger
from kisan_sathi.asr import ASRUnavailable, BadAudio, Transcriber
from kisan_sathi.assistant import Assistant, load_contacts
from kisan_sathi.config import CROPS, DATA_DIR, Settings
from kisan_sathi.db import Database, NotFound
from kisan_sathi.llm import ChatModel, LlamaCppModel
from kisan_sathi.retrieval import GuideIndex
from kisan_sathi.router import pick_guide
from kisan_sathi.safety import second_look
from kisan_sathi.visitors import Visitors

WEB_DIR = Path(__file__).resolve().parent / "web"
MAX_AUDIO_BYTES = 2_500_000  # a little over 60 seconds of 16 kHz mono 16-bit audio
MAX_WAITING = 4  # the model answers one question at a time; more than this would wait minutes
HISTORY_MESSAGES = 4  # two questions and their answers
VISITOR = r"^[A-Za-z0-9-]{32,64}$"

Lang = Literal["en", "hi", "hinglish"]
Crop = Literal["wheat", "potato"]
Unit = Literal["acre", "hectare", "bigha"]
SowDate = Annotated[date, Field(ge=date(2000, 1, 1), le=date(2100, 1, 1))]
RowId = Annotated[int, PathParam(ge=1, lt=2**63)]


class _Body(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")


class ProfileIn(_Body):
    name: str = Field(min_length=1, max_length=80)
    state: str = Field(max_length=80)
    district: str = Field(max_length=80)
    language: Lang


class LedgerText(_Body):
    text: str = Field(min_length=1, max_length=500)


class LedgerIn(_Body):
    date: date
    type: Literal["sale", "purchase"]
    item: str = Field(min_length=1, max_length=120)
    quantity: float | None = Field(default=None, gt=0, allow_inf_nan=False)
    unit: str | None = Field(default=None, max_length=30)
    amount: float = Field(gt=0, lt=1e9, allow_inf_nan=False)


class CalendarIn(_Body):
    crop: Crop
    variety: str = Field(default="", max_length=80)
    sow_date: SowDate
    area: float | None = Field(default=None, gt=0, le=1000, allow_inf_nan=False)
    area_unit: Unit | None = None


class FieldIn(_Body):
    sow_date: SowDate
    variety: str | None = Field(default=None, max_length=80)
    area: float | None = Field(default=None, gt=0, le=1000, allow_inf_nan=False)
    area_unit: Unit | None = None


class FarmIn(_Body):
    bigha_per_acre: float | None = Field(default=None, ge=0.5, le=10, allow_inf_nan=False)
    water_source: str = Field(default="", max_length=60)
    memory: bool = True


class WateringIn(_Body):
    date: SowDate


class StatusIn(_Body):
    status: Literal["pending", "done", "skipped"]


class Turn(_Body):
    role: Literal["user", "assistant"]
    content: str = Field(max_length=4000)


_HISTORY = TypeAdapter(list[Turn])


class ApiError(Exception):
    """An error with a stable code for the front end."""

    def __init__(self, status: int, code: str, message: str) -> None:
        super().__init__(message)
        self.status, self.code, self.message = status, code, message


def _error(status: int, code: str, message: str) -> JSONResponse:
    return JSONResponse({"error": {"code": code, "message": message}}, status_code=status)


def create_app(settings: Settings, model: ChatModel | None = None) -> FastAPI:
    """Build the app. Tests pass a fake `model`; otherwise the configured backend is used."""
    app = FastAPI(title="Kisan-Sathi")
    # There is no login, so a web page must not reach the local server through its own host name.
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=list(settings.allowed_hosts))
    if settings.public:
        visitors = Visitors(settings.db_path.parent / "visitors")

        def store(x_visitor: Annotated[str, Header(pattern=VISITOR)]) -> Database:
            return visitors.database(x_visitor)

        def maybe_store(
            x_visitor: Annotated[str | None, Header(pattern=VISITOR)] = None,
        ) -> Database | None:
            return visitors.database(x_visitor) if x_visitor else None
    else:
        own = Database(settings.db_path)
        own.init()

        def store() -> Database:
            return own

        maybe_store = store

    Store = Annotated[Database, Depends(store)]
    MaybeStore = Annotated[Database | None, Depends(maybe_store)]
    queue = threading.BoundedSemaphore(MAX_WAITING)
    templates = calendar.load_templates(DATA_DIR / "crop_calendar.json")
    contacts = load_contacts(DATA_DIR / "contacts.json")
    if model is None and settings.backend == "llama_cpp":
        model = LlamaCppModel(
            settings.model_path, settings.n_ctx, settings.n_threads, settings.n_gpu_layers
        )
    transcriber = Transcriber(settings.whisper_path, settings.n_threads)
    index = GuideIndex.from_folder(DATA_DIR)
    assistant = Assistant(index, contacts, model)
    if settings.public and getattr(model, "available", False):
        # Load the weights and read the fixed prompts now, so that the first visitor does not wait.
        def warm_up() -> None:
            second_look("gehun", model)
            for crop in ("wheat", "potato"):
                pick_guide("gehun", index.pool("", crop), model)

        threading.Thread(target=warm_up, daemon=True).start()

    @app.exception_handler(ApiError)
    def on_api_error(_: Request, exc: ApiError) -> JSONResponse:
        return _error(exc.status, exc.code, exc.message)

    @app.exception_handler(NotFound)
    def on_not_found(_: Request, exc: NotFound) -> JSONResponse:
        return _error(404, "not_found", str(exc))

    @app.exception_handler(RequestValidationError)
    def on_invalid(_: Request, exc: RequestValidationError) -> JSONResponse:
        first = exc.errors()[0]
        field = ".".join(str(part) for part in first["loc"][1:])
        return _error(422, "invalid", f"{field}: {first['msg']}")

    @app.exception_handler(sqlite3.IntegrityError)
    def on_constraint(_: Request, exc: sqlite3.IntegrityError) -> JSONResponse:
        return _error(422, "invalid", str(exc))

    @app.get("/api/health")
    def health() -> dict[str, Any]:
        ready = getattr(model, "available", True) if model is not None else False
        return {
            "mode": "demo" if model is None else "llama_cpp",
            "model": "none" if model is None else settings.model_path.stem,
            "model_ready": ready,
            "asr_ready": transcriber.available,
            "public": settings.public,
        }

    @app.get("/api/profile")
    def get_profile(db: Store) -> dict[str, str] | None:
        return db.get_profile()

    @app.put("/api/profile")
    def put_profile(db: Store, body: ProfileIn) -> dict[str, str]:
        return db.save_profile(**body.model_dump())

    @app.delete("/api/profile", status_code=204)
    def delete_profile(db: Store) -> None:
        db.delete_profile()

    @app.get("/api/farm")
    def get_farm(db: Store) -> dict[str, Any]:
        return db.get_farm()

    @app.put("/api/farm")
    def put_farm(db: Store, body: FarmIn) -> dict[str, Any]:
        return db.save_farm(**body.model_dump())

    @app.get("/api/crops")
    def crops() -> list[dict[str, Any]]:
        return [{"key": crop, "display": templates[crop]["display"]} for crop in CROPS]

    @app.get("/api/contacts")
    def get_contacts() -> list[dict[str, Any]]:
        return contacts

    @app.post("/api/ask")
    def ask(
        db: MaybeStore,
        lang: Annotated[Lang, Form()],
        crop: Annotated[Crop, Form()],
        message: Annotated[str, Form(max_length=2000)] = "",
        history: Annotated[str, Form(max_length=40000)] = "[]",
    ) -> StreamingResponse:
        try:
            turns = [t.model_dump() for t in _HISTORY.validate_json(history)][-HISTORY_MESSAGES:]
        except ValidationError as exc:
            raise ApiError(422, "invalid", "history is not a list of chat turns") from exc
        if not message.strip():
            raise ApiError(422, "invalid", "message is empty")
        if not queue.acquire(blocking=False):
            raise ApiError(429, "busy", "Too many questions are waiting. Try again in a minute.")
        records = None
        if db is not None and db.get_farm()["memory"]:
            records = {"farm": db.get_farm(), "calendars": db.list_calendars()}
        events = assistant.ask(message.strip(), lang, crop, turns, records)
        return EventStream(events, queue.release)

    @app.post("/api/transcribe")
    def transcribe(
        lang: Annotated[Lang, Form()], audio: Annotated[UploadFile, File()]
    ) -> dict[str, str]:
        """Return text for the farmer to check. A mishearing must never be sent unseen."""
        data = audio.file.read(MAX_AUDIO_BYTES + 1)
        if len(data) > MAX_AUDIO_BYTES:
            raise ApiError(413, "audio_too_large", "The recording is too long.")
        try:
            text = transcriber.transcribe(data, lang)
        except BadAudio as exc:
            raise ApiError(422, "asr_empty", str(exc)) from exc
        except ASRUnavailable as exc:
            raise ApiError(503, "asr_unavailable", str(exc)) from exc
        if not text:
            raise ApiError(422, "asr_empty", "No speech was recognised.")
        return {"text": text}

    @app.post("/api/ledger/parse")
    def parse_ledger(body: LedgerText) -> ledger.ParsedEntry:
        return ledger.parse(body.text, date.today(), model)

    @app.get("/api/ledger")
    def get_ledger(db: Store) -> dict[str, Any]:
        return {"summary": db.ledger_summary(), "entries": db.list_ledger_entries()}

    @app.post("/api/ledger", status_code=201)
    def add_ledger(db: Store, body: LedgerIn) -> dict[str, Any]:
        return db.add_ledger_entry(**body.model_dump())

    @app.get("/api/ledger/export")
    def export_ledger(db: Store) -> Response:
        out = io.StringIO()
        fields = ["date", "type", "item", "quantity", "unit", "amount"]
        writer = csv.DictWriter(out, fields, extrasaction="ignore")
        writer.writeheader()
        for entry in db.list_ledger_entries():
            writer.writerow({k: _csv_safe(v) for k, v in entry.items()})
        headers = {"Content-Disposition": 'attachment; filename="kisan-sathi-ledger.csv"'}
        return Response("\ufeff" + out.getvalue(), media_type="text/csv", headers=headers)

    @app.delete("/api/ledger/{entry_id}", status_code=204)
    def delete_ledger(db: Store, entry_id: RowId) -> None:
        db.delete_ledger_entry(entry_id)

    @app.delete("/api/ledger", status_code=204)
    def clear_ledger(db: Store) -> None:
        db.clear_ledger()

    @app.get("/api/calendars")
    def list_calendars(db: Store) -> list[dict[str, Any]]:
        return db.list_calendars()

    def sown(db: Database, saved: dict[str, Any]) -> dict[str, Any]:
        """A sowing date in the past means that the sowing itself is done, not overdue."""
        first = saved["tasks"][0]
        if saved["sow_date"] >= date.today().isoformat() or first["status"] != "pending":
            return saved
        db.set_task_status(first["id"], "done")
        return db.get_calendar(saved["id"]) or saved

    @app.post("/api/calendars", status_code=201)
    def add_calendar(db: Store, body: CalendarIn) -> dict[str, Any]:
        tasks = calendar.build_tasks(body.crop, body.sow_date)
        area = body.area if body.area_unit else None
        saved = db.add_calendar(
            body.crop, body.variety, body.sow_date, tasks, area, body.area_unit if area else None
        )
        return sown(db, saved)

    @app.patch("/api/calendars/{calendar_id}")
    def move_calendar(db: Store, calendar_id: RowId, body: FieldIn) -> dict[str, Any]:
        current = db.get_calendar(calendar_id)
        if current is None:
            raise NotFound(f"calendar {calendar_id} not found")
        tasks = calendar.build_tasks(current["crop"], body.sow_date)
        # Only what was sent changes. A sample that the farmer edits becomes the farmer's own.
        changes = body.model_dump(exclude={"sow_date"}, exclude_unset=True)
        if "area" in changes and not (changes["area"] and changes.get("area_unit")):
            changes |= {"area": None, "area_unit": None}
        db.update_field(calendar_id, changes)
        return sown(db, db.update_calendar_dates(calendar_id, body.sow_date, tasks))

    @app.delete("/api/calendars/{calendar_id}", status_code=204)
    def delete_calendar(db: Store, calendar_id: RowId) -> None:
        db.delete_calendar(calendar_id)

    @app.post("/api/calendars/{calendar_id}/waterings", status_code=201)
    def add_watering(db: Store, calendar_id: RowId, body: WateringIn) -> dict[str, Any]:
        field = db.get_calendar(calendar_id)
        if field is None:
            raise NotFound(f"calendar {calendar_id} not found")
        if not field["sow_date"] <= body.date.isoformat() <= date.today().isoformat():
            raise ApiError(422, "invalid", "date must be between the sowing date and today")
        stage = farm.watered_stage(field["tasks"], body.date)
        return {"id": db.add_watering(calendar_id, body.date, stage)}

    @app.delete("/api/waterings/{watering_id}", status_code=204)
    def delete_watering(db: Store, watering_id: RowId) -> None:
        db.delete_watering(watering_id)

    @app.patch("/api/tasks/{task_id}", status_code=204)
    def set_task(db: Store, task_id: RowId, body: StatusIn) -> None:
        db.set_task_status(task_id, body.status)

    @app.get("/api/nudges")
    def nudges(db: Store, lang: Lang = "en") -> list[dict[str, Any]]:
        own = [c for c in db.list_calendars() if not c["sample"]]
        return calendar.build_nudges(own, lang, date.today())

    @app.delete("/api/data", status_code=204)
    def reset(db: Store) -> None:
        db.reset()

    @app.get("/")
    def home() -> FileResponse:
        return FileResponse(WEB_DIR / "index.html")

    app.mount("/static", StaticFiles(directory=WEB_DIR), name="static")
    return app


class EventStream(StreamingResponse):
    """Sends events as JSON lines and stops the model if the browser disconnects."""

    def __init__(
        self, events: Generator[dict[str, Any]], on_close: Callable[[], None] = lambda: None
    ) -> None:
        self._on_close = on_close
        self._lines = _ndjson(events)
        super().__init__(self._lines, media_type="application/x-ndjson")

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        try:
            await super().__call__(scope, receive, send)
        finally:
            self._lines.close()  # otherwise the unfinished answer keeps the model lock
            self._on_close()


def _ndjson(events: Generator[dict[str, Any]]) -> Generator[str]:
    with closing(events):
        for event in events:
            yield json.dumps(event, ensure_ascii=False) + "\n"


def _csv_safe(value: Any) -> Any:
    """Stop spreadsheets from running a cell such as "=cmd()" as a formula."""
    return f"'{value}" if isinstance(value, str) and value[:1] in "=+-@" and value else value


if __name__ == "__main__":
    config = Settings.from_env()
    uvicorn.run(create_app(config), host=config.host, port=config.port)
