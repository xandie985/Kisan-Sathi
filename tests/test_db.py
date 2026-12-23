import sqlite3
from datetime import date
from pathlib import Path

import pytest

from kisan_sathi.db import Database, NotFound


@pytest.fixture
def db(tmp_path: Path) -> Database:
    database = Database(tmp_path / "nested" / "test.db")
    database.init()
    return database


def task(stage: str, day: str) -> dict:
    return {
        "stage": stage,
        "action": {"en": stage, "hi": "सिंचाई", "hinglish": stage},
        "advice": {"en": "a", "hi": "b", "hinglish": "c"},
        "target_date": day,
        "window_start": day,
        "window_end": day,
    }


def add(db: Database, amount=100, type="sale", day="2026-12-01", quantity=2) -> dict:
    return db.add_ledger_entry(day, type, "wheat", quantity, "quintal", amount)


def count(db: Database, table: str) -> int:
    with db.connect() as conn:
        return conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]


def test_init_is_idempotent_and_uses_wal(db):
    add(db)
    db.init()
    assert count(db, "ledger") == 1
    with db.connect() as conn:
        assert conn.execute("PRAGMA journal_mode").fetchone()[0] == "wal"
        assert conn.execute("PRAGMA foreign_keys").fetchone()[0] == 1


def test_connection_rolls_back_and_closes_on_error(db):
    with pytest.raises(RuntimeError):
        with db.connect() as conn:
            conn.execute("INSERT INTO calendars (crop, variety, sow_date) VALUES ('a','b',date())")
            raise RuntimeError("boom")
    assert count(db, "calendars") == 0
    with pytest.raises(sqlite3.ProgrammingError):
        conn.execute("SELECT 1")


def test_profile_is_a_single_row(db):
    assert db.get_profile() is None
    db.save_profile("A", "UP", "Kanpur Dehat", "hi")
    saved = db.save_profile("B", "UP", "Unnao", "hinglish")
    assert db.get_profile() == saved
    assert count(db, "profile") == 1


def test_ledger_entry_shape(db):
    entry = add(db, day=date(2026, 12, 1))
    assert set(entry) == {"id", "date", "type", "item", "quantity", "unit", "amount", "created_at"}
    assert entry["date"] == "2026-12-01"
    assert isinstance(entry["amount"], float) and isinstance(entry["quantity"], float)
    assert db.list_ledger_entries() == [entry]
    assert add(db, quantity=None)["quantity"] is None


@pytest.mark.parametrize(
    "bad",
    [
        {"type": "gift"},
        {"amount": -1},
        {"amount": None},
        {"amount": "lots"},
        {"amount": float("inf")},
        {"amount": float("nan")},
        {"quantity": "many"},
        {"day": "2026-02-29"},
        {"day": "01-12-2026"},
    ],
)
def test_ledger_constraints(db, bad):
    with pytest.raises(sqlite3.IntegrityError):
        add(db, **bad)
    assert count(db, "ledger") == 0


def test_ledger_summary(db):
    assert db.ledger_summary() == {"income": 0.0, "expense": 0.0, "balance": 0.0}
    add(db, amount=0.1)
    add(db, amount=0.2)
    add(db, amount=1000, type="purchase")
    assert db.ledger_summary() == {"income": 0.3, "expense": 1000.0, "balance": -999.7}


def test_ledger_order_delete_and_clear(db):
    old = add(db, day="2026-01-01")
    new = add(db, day="2026-03-01")
    assert [e["id"] for e in db.list_ledger_entries()] == [new["id"], old["id"]]
    db.delete_ledger_entry(old["id"])
    with pytest.raises(NotFound):
        db.delete_ledger_entry(old["id"])
    db.clear_ledger()
    assert db.list_ledger_entries() == []


def test_calendar_round_trip(db):
    calendar = db.add_calendar(
        "wheat", "HD", date(2026, 11, 10), [task("b", "2026-12-01"), task("a", "2026-11-10")]
    )
    assert calendar["sow_date"] == "2026-11-10"
    assert [t["stage"] for t in calendar["tasks"]] == ["a", "b"]
    assert calendar["tasks"][0]["action"]["hi"] == "सिंचाई"
    assert calendar["tasks"][0]["status"] == "pending"
    assert db.get_calendar(calendar["id"]) == calendar
    assert db.list_calendars() == [calendar]
    assert db.get_calendar(999) is None


def test_add_calendar_is_atomic(db):
    with pytest.raises(sqlite3.IntegrityError):
        db.add_calendar("wheat", "", "2026-11-10", [task("a", "2026-11-10"), task("b", "bad")])
    assert db.list_calendars() == []


def test_task_status(db):
    calendar = db.add_calendar("wheat", "", "2026-11-10", [task("a", "2026-11-10")])
    task_id = calendar["tasks"][0]["id"]
    db.set_task_status(task_id, "skipped")
    assert db.get_calendar(calendar["id"])["tasks"][0]["status"] == "skipped"
    with pytest.raises(sqlite3.IntegrityError):
        db.set_task_status(task_id, "later")
    with pytest.raises(NotFound):
        db.set_task_status(999, "done")


def test_recalculation_keeps_ids_and_status(db):
    calendar = db.add_calendar(
        "wheat", "", "2026-11-10", [task("a", "2026-11-10"), task("gone", "2026-11-20")]
    )
    done_id = calendar["tasks"][0]["id"]
    db.set_task_status(done_id, "done")
    updated = db.update_calendar_dates(
        calendar["id"], "2026-11-20", [task("a", "2026-11-20"), task("new", "2026-12-10")]
    )
    assert updated["sow_date"] == "2026-11-20"
    first, second = updated["tasks"]
    assert (first["id"], first["status"], first["target_date"]) == (done_id, "done", "2026-11-20")
    assert (second["stage"], second["status"]) == ("new", "pending")
    with pytest.raises(NotFound):
        db.update_calendar_dates(999, "2026-11-20", [])


def test_delete_calendar_cascades(db):
    first = db.add_calendar("wheat", "", "2026-11-10", [task("a", "2026-11-10")])
    db.add_calendar("potato", "", "2026-10-20", [task("a", "2026-10-20")])
    db.delete_calendar(first["id"])
    assert count(db, "tasks") == 1
    with pytest.raises(NotFound):
        db.delete_calendar(first["id"])


def test_reset(db):
    db.save_profile("A", "UP", "Unnao", "en")
    add(db)
    db.add_calendar("wheat", "", "2026-11-10", [task("a", "2026-11-10")])
    db.reset()
    assert db.get_profile() is None
    assert db.list_ledger_entries() == [] and db.list_calendars() == []
    assert count(db, "tasks") == 0
