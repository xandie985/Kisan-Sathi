import json
from datetime import date, timedelta

import pytest
from fastapi.testclient import TestClient

from kisan_sathi import farm
from kisan_sathi.db import Database
from tests.conftest import FakeModel

TODAY = date(2026, 12, 24)


def ago(days: int) -> str:
    return (date.today() - timedelta(days=days)).isoformat()


def ask(client: TestClient, message: str, **extra: str) -> list[dict]:
    form = {"message": message, "lang": "en", "crop": "wheat"} | extra
    events = [json.loads(line) for line in client.post("/api/ask", data=form).text.splitlines()]
    return [e for e in events if e["type"] not in ("status", "done")]


def add_field(client: TestClient, days: int, crop: str = "wheat", **extra: object) -> dict:
    body = {"crop": crop, "sow_date": ago(days)} | extra
    return client.post("/api/calendars", json=body).json()


@pytest.mark.parametrize(
    "question,about",
    [
        ("When should I water my wheat?", "water"),
        ("gehun mein agli sinchai kab karein", "water"),
        ("गेहूँ में पानी कब दें", "water"),
        ("when should I stop watering potato", "stop"),
        ("when do I harvest", "harvest"),
        ("what should I do now?", "next"),
        ("ab kya karna hai", "next"),
        ("what should I do about yellow leaves", None),
        ("water is standing in my field", None),
        ("how much DAP per acre", None),
    ],
)
def test_topic(question: str, about: str | None) -> None:
    assert farm.topic(question) == about


@pytest.mark.parametrize(
    "message,expected",
    [
        ("I sowed wheat on 10 November in 2 acres", ("sowing", "wheat", "2026-11-10", 2.0)),
        ("maine aaj aloo boya", ("sowing", "potato", "2026-12-24", None)),
        ("गेहूँ 20 दिन पहले बोया", ("sowing", "wheat", "2026-12-04", None)),
        ("I watered the wheat today", ("watering", "wheat", "2026-12-24", None)),
        ("kal pani diya", ("watering", "wheat", "2026-12-23", None)),
    ],
)
def test_reports_are_recognised(message: str, expected: tuple) -> None:
    report = farm.proposal(message, "wheat", TODAY)
    assert report["only"]
    got = (report["kind"], report["crop"], report["date"], report.get("area"))
    assert got == expected


@pytest.mark.parametrize(
    "message",
    [
        "when should wheat be sown",
        "kab boya jaye gehun",
        "I will sow wheat tomorrow",
        "I have not watered today",
        "I sowed wheat",  # no day: nothing to save
        "how much water did I give",
        "pani bhar gaya khet mein",
    ],
)
def test_questions_and_plans_are_not_saved(message: str) -> None:
    assert farm.proposal(message, "wheat", TODAY) is None


def test_a_report_with_a_problem_is_still_answered() -> None:
    report = farm.proposal("I watered yesterday and now the leaves are yellow", "wheat", TODAY)
    assert report and not report["only"]


def test_the_next_watering_uses_the_farmers_own_dates(client: TestClient) -> None:
    add_field(client, 23)
    events = ask(client, "when should I water?")
    assert events[0]["type"] == "farm"
    assert events[0]["title"] == "Your Wheat · day 23"
    assert events[0]["lines"][0].startswith("First irrigation (crown root initiation): due now")


def test_watering_completes_its_stage_and_can_be_undone(client: TestClient) -> None:
    field = add_field(client, 23)
    url = f"/api/calendars/{field['id']}/waterings"
    first = client.post(url, json={"date": ago(1)}).json()["id"]
    assert client.post(url, json={"date": ago(1)}).json()["id"] == first
    stages = {t["stage"]: t["status"] for t in client.get("/api/calendars").json()[0]["tasks"]}
    assert stages["cri_irrigation"] == "done" and stages["first_node_irrigation"] == "pending"
    lines = ask(client, "when should I water?")[0]["lines"]
    assert lines[0].startswith("Last watered") and lines[1].startswith("Second irrigation")
    assert client.delete(f"/api/waterings/{first}").status_code == 204
    stages = {t["stage"]: t["status"] for t in client.get("/api/calendars").json()[0]["tasks"]}
    assert stages["cri_irrigation"] == "pending"


@pytest.mark.parametrize("day", [ago(-1), ago(40)])
def test_a_watering_outside_the_crop_is_refused(client: TestClient, day: str) -> None:
    field = add_field(client, 23)
    response = client.post(f"/api/calendars/{field['id']}/waterings", json={"date": day})
    assert response.status_code == 422


def test_potato_is_counted_from_the_last_watering(client: TestClient) -> None:
    field = add_field(client, 30, crop="potato")
    client.post(f"/api/calendars/{field['id']}/waterings", json={"date": ago(2)})
    lines = ask(client, "when to water next", crop="potato")[0]["lines"]
    assert any(line.startswith("Next watering:") for line in lines)


def test_amounts_use_the_saved_field(client: TestClient, model: FakeModel) -> None:
    add_field(client, 5, area=2, area_unit="acre")
    events = ask(client, "how much seed for wheat")
    box = next(e for e in events if e["type"] == "amounts")
    assert box["title"] == "For your field of 2 acres" and "about 81" in box["lines"][0]
    assert "2 acres" not in model.prompts[-1][0]["content"]


def test_the_farmers_bigha_size_is_used(client: TestClient) -> None:
    before = next(e for e in ask(client, "seed for 4 bigha wheat") if e["type"] == "amounts")
    assert before["note"]
    client.put("/api/farm", json={"bigha_per_acre": 2})
    after = next(e for e in ask(client, "seed for 4 bigha wheat") if e["type"] == "amounts")
    assert after["title"] == "For 4 bigha" and after["note"] is None
    assert "about 81" in after["lines"][0]  # 4 bigha at 2 to the acre is 2 acres


def test_nothing_is_saved_without_a_yes(client: TestClient, model: FakeModel) -> None:
    events = ask(client, "I sowed wheat today in 2 acres")
    assert [e["type"] for e in events] == ["remember"]
    assert client.get("/api/calendars").json() == [] and model.prompts == []
    saved = client.post("/api/calendars", json=events[0]["payload"]).json()
    assert (saved["area"], saved["area_unit"]) == (2, "acre")
    assert "remember" not in [e["type"] for e in ask(client, "I sowed wheat today in 2 acres")]


def test_memory_off_uses_and_offers_nothing(client: TestClient) -> None:
    add_field(client, 23, area=2, area_unit="acre")
    client.put("/api/farm", json={"memory": False})
    kinds = {e["type"] for e in ask(client, "when should I water wheat?")}
    assert not kinds & {"farm", "remember"}
    assert not {e["type"] for e in ask(client, "I watered today")} & {"farm", "remember"}


def test_delete_all_forgets_the_farm(client: TestClient) -> None:
    field = add_field(client, 23)
    client.post(f"/api/calendars/{field['id']}/waterings", json={"date": ago(0)})
    client.put("/api/farm", json={"bigha_per_acre": 1.6, "water_source": "tubewell"})
    client.delete("/api/data")
    assert client.get("/api/calendars").json() == []
    assert client.get("/api/farm").json()["bigha_per_acre"] is None


def test_an_older_database_gains_the_new_columns(tmp_path) -> None:
    db = Database(tmp_path / "old.db")
    with db.connect() as conn:
        conn.execute(
            "CREATE TABLE calendars (id INTEGER PRIMARY KEY AUTOINCREMENT, crop TEXT NOT NULL, "
            "variety TEXT NOT NULL, sow_date TEXT NOT NULL)"
        )
        conn.execute("INSERT INTO calendars VALUES (1, 'wheat', '', '2026-11-10')")
    db.init()
    db.init()  # running it again changes nothing
    field = db.list_calendars()[0]
    assert field["area"] is None and field["sample"] is False
