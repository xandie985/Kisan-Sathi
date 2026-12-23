import json
from datetime import date, timedelta
from pathlib import Path

import pytest

from kisan_sathi.calendar import TEMPLATES_PATH, build_nudges, build_tasks, load_templates
from kisan_sathi.db import Database


def names(word: str) -> dict:
    return {"en": f"{word}-en", "hi": f"{word}-hi", "hinglish": f"{word}-hing"}


def stage(key: str, offset: int, window: list[int]) -> dict:
    return {
        "key": key,
        "day_offset": offset,
        "window": window,
        "action": names(key),
        "advice": names("advice"),
    }


TEMPLATES = {
    "wheat": {
        "display": names("Wheat"),
        "stages": [stage("sowing", 0, [0, 0]), stage("cri", 21, [20, 25])],
    }
}
SOWN = date(2026, 11, 10)


def calendar(ident: int = 1, sown: date = SOWN, done: tuple = ("sowing",), variety="") -> dict:
    tasks = [
        {**t, "id": ident * 10 + i, "status": "done" if t["stage"] in done else "pending"}
        for i, t in enumerate(build_tasks("wheat", sown, TEMPLATES))
    ]
    return {"id": ident, "crop": "wheat", "variety": variety, "tasks": tasks}


def nudges(calendars: list, today: date, lang: str = "en") -> list:
    return build_nudges(calendars, lang, today, TEMPLATES)


@pytest.mark.parametrize(
    "sown, expected",
    [
        (date(2026, 1, 31), "2026-02-21"),
        (date(2027, 2, 8), "2027-03-01"),
        (date(2028, 2, 8), "2028-02-29"),
        (date(2026, 12, 11), "2027-01-01"),
    ],
)
def test_build_tasks_across_boundaries(sown, expected):
    assert build_tasks("wheat", sown, TEMPLATES)[1]["target_date"] == expected


def test_build_tasks_shape_and_unknown_crop():
    first = build_tasks("wheat", SOWN, TEMPLATES)[1]
    assert first["stage"] == "cri"
    assert (first["window_start"], first["window_end"]) == ("2026-11-30", "2026-12-05")
    assert first["action"] == names("cri")
    with pytest.raises(ValueError):
        build_tasks("rice", SOWN, TEMPLATES)


@pytest.mark.parametrize(
    "day, state, days",
    [
        (19, "upcoming", 1),
        (20, "today", 0),
        (25, "today", 0),
        (26, "overdue", 1),
    ],
)
def test_nudge_window_edges(day, state, days):
    [nudge] = nudges([calendar()], SOWN + timedelta(days=day))
    assert (nudge["state"], nudge["days"]) == (state, days)
    assert (nudge["calendar_id"], nudge["crop"], nudge["task_id"]) == (1, "wheat", 11)


@pytest.mark.parametrize("lang, suffix", [("en", "en"), ("hi", "hi"), ("hinglish", "hing")])
@pytest.mark.parametrize("day", [10, 22, 30])
def test_nudge_languages(lang, suffix, day):
    [nudge] = nudges([calendar(variety="HD")], SOWN + timedelta(days=day), lang)
    assert nudge["text"].startswith(f"Wheat-{suffix} (HD): ")
    assert nudge["text"].endswith(f"cri-{suffix}")
    assert str(nudge["days"]) in nudge["text"] or nudge["state"] == "today"
    assert any("\u0900" <= c <= "\u097f" for c in nudge["text"]) == (lang == "hi")


def test_earliest_pending_task_and_nothing_pending():
    assert nudges([calendar(done=())], SOWN)[0]["task_id"] == 10
    assert nudges([calendar(done=("sowing", "cri"))], SOWN) == []
    assert build_nudges([], "en", SOWN) == []


def test_skipped_task_is_passed_over():
    entry = calendar(done=())
    entry["tasks"][0]["status"] = "skipped"
    assert nudges([entry], SOWN)[0]["task_id"] == 11


def test_nudges_sorted_by_urgency():
    today = date(2026, 12, 20)
    offsets = {1: 0, 2: 22, 3: 40, 4: 60, 5: 5}
    entries = [calendar(i, today - timedelta(days=d)) for i, d in offsets.items()]
    result = nudges(entries, today)
    assert [n["calendar_id"] for n in result] == [4, 3, 2, 5, 1]
    assert [n["state"] for n in result] == ["overdue"] * 2 + ["today"] + ["upcoming"] * 2


def test_unknown_language():
    with pytest.raises(ValueError):
        nudges([calendar()], SOWN, "fr")


def test_load_templates_is_cached(tmp_path: Path):
    path = tmp_path / "calendar.json"
    path.write_text(json.dumps(TEMPLATES), encoding="utf-8")
    assert load_templates(path) == TEMPLATES
    assert load_templates(path) is load_templates(path)


@pytest.mark.skipif(not TEMPLATES_PATH.exists(), reason="crop_calendar.json not written yet")
def test_real_templates(tmp_path: Path):
    templates = load_templates(TEMPLATES_PATH)
    assert {"wheat", "potato"} <= set(templates)
    db = Database(tmp_path / "test.db")
    db.init()
    for crop, template in templates.items():
        tasks = build_tasks(crop, SOWN, templates)
        assert tasks
        for item in tasks:
            assert item["window_start"] <= item["target_date"] <= item["window_end"]
            assert set(item["action"]) == set(item["advice"]) == {"en", "hi", "hinglish"}
        saved = db.add_calendar(crop, "", SOWN, tasks)
        for lang in ("en", "hi", "hinglish"):
            assert template["display"][lang]
            assert build_nudges([saved], lang, SOWN, templates)
