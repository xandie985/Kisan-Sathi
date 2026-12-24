"""SQLite storage for the profile, ledger and crop calendars. No other I/O, no domain logic."""

import json
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import date, datetime
from pathlib import Path
from typing import Any

SCHEMA = """
CREATE TABLE IF NOT EXISTS profile (
    id INTEGER PRIMARY KEY CHECK (id = 1),
    name TEXT NOT NULL,
    state TEXT NOT NULL,
    district TEXT NOT NULL,
    language TEXT NOT NULL CHECK (language IN ('en', 'hi', 'hinglish'))
);
CREATE TABLE IF NOT EXISTS ledger (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT NOT NULL CHECK (date IS date(date)),
    type TEXT NOT NULL CHECK (type IN ('sale', 'purchase')),
    item TEXT NOT NULL,
    quantity REAL CHECK (typeof(quantity) IN ('real', 'null')),
    unit TEXT,
    amount REAL NOT NULL CHECK (typeof(amount) = 'real' AND amount >= 0 AND amount < 9e999),
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS calendars (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    crop TEXT NOT NULL,
    variety TEXT NOT NULL,
    sow_date TEXT NOT NULL CHECK (sow_date IS date(sow_date))
);
CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    calendar_id INTEGER NOT NULL REFERENCES calendars(id) ON DELETE CASCADE,
    stage TEXT NOT NULL,
    action TEXT NOT NULL,
    advice TEXT NOT NULL,
    target_date TEXT NOT NULL CHECK (target_date IS date(target_date)),
    window_start TEXT NOT NULL CHECK (window_start IS date(window_start)),
    window_end TEXT NOT NULL CHECK (window_end IS date(window_end)),
    status TEXT NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'done', 'skipped')),
    UNIQUE (calendar_id, stage),
    CHECK (window_start <= window_end)
);
"""

SAMPLE = "sample"  # stored as created_at for made-up entries in the public demo

UPSERT_TASK = """
INSERT INTO tasks (calendar_id, stage, action, advice, target_date, window_start, window_end)
VALUES (:calendar_id, :stage, :action, :advice, :target_date, :window_start, :window_end)
ON CONFLICT (calendar_id, stage) DO UPDATE SET
    action = excluded.action, advice = excluded.advice, target_date = excluded.target_date,
    window_start = excluded.window_start, window_end = excluded.window_end
"""


class NotFound(LookupError):
    """Raised when an update or delete targets an ID that does not exist."""


class Database:
    """Single-user store. Every method opens its own short-lived connection."""

    def __init__(self, path: Path) -> None:
        self.path = Path(path)

    @contextmanager
    def connect(self) -> Iterator[sqlite3.Connection]:
        """Yield a connection that commits on success, rolls back on error and always closes."""
        conn = sqlite3.connect(self.path)
        try:
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA foreign_keys = ON")
            conn.execute("PRAGMA journal_mode = WAL")
            yield conn
            conn.commit()
        except BaseException:
            conn.rollback()
            raise
        finally:
            conn.close()

    def init(self) -> None:
        """Create the parent directory and tables if missing."""
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.connect() as conn:
            conn.executescript(SCHEMA)

    def get_profile(self) -> dict[str, str] | None:
        with self.connect() as conn:
            row = conn.execute("SELECT name, state, district, language FROM profile").fetchone()
        return dict(row) if row else None

    def save_profile(self, name: str, state: str, district: str, language: str) -> dict[str, str]:
        profile = {"name": name, "state": state, "district": district, "language": language}
        with self.connect() as conn:
            conn.execute(
                "INSERT INTO profile (id, name, state, district, language) "
                "VALUES (1, :name, :state, :district, :language) "
                "ON CONFLICT (id) DO UPDATE SET name = excluded.name, state = excluded.state, "
                "district = excluded.district, language = excluded.language",
                profile,
            )
        return profile

    def add_ledger_entry(
        self,
        date: date | str,
        type: str,
        item: str,
        quantity: float | None,
        unit: str | None,
        amount: float,
        created_at: str | None = None,
    ) -> dict[str, Any]:
        created_at = created_at or datetime.now().isoformat(timespec="seconds")
        with self.connect() as conn:
            row = conn.execute(
                "INSERT INTO ledger (date, type, item, quantity, unit, amount, created_at) "
                "VALUES (?, ?, ?, ?, ?, ?, ?) RETURNING *",
                (str(date), type, item, quantity, unit, amount, created_at),
            ).fetchone()
            entry = dict(row)
        # RETURNING reports values before REAL affinity is applied, so ints stay ints.
        entry["amount"] = float(entry["amount"])
        if entry["quantity"] is not None:
            entry["quantity"] = float(entry["quantity"])
        return entry

    def list_ledger_entries(self) -> list[dict[str, Any]]:
        """Newest date first."""
        with self.connect() as conn:
            rows = conn.execute("SELECT * FROM ledger ORDER BY date DESC, id DESC").fetchall()
        return [dict(row) for row in rows]

    def delete_ledger_entry(self, entry_id: int) -> None:
        with self.connect() as conn:
            if conn.execute("DELETE FROM ledger WHERE id = ?", (entry_id,)).rowcount == 0:
                raise NotFound(f"ledger entry {entry_id} not found")

    def clear_ledger(self) -> None:
        with self.connect() as conn:
            conn.execute("DELETE FROM ledger")

    def ledger_summary(self) -> dict[str, float]:
        with self.connect() as conn:
            row = conn.execute(
                "SELECT TOTAL(CASE WHEN type = 'sale' THEN amount END) AS income, "
                "TOTAL(CASE WHEN type = 'purchase' THEN amount END) AS expense FROM ledger"
            ).fetchone()
        income, expense = round(row["income"], 2), round(row["expense"], 2)
        return {"income": income, "expense": expense, "balance": round(income - expense, 2)}

    def add_calendar(
        self, crop: str, variety: str, sow_date: date | str, tasks: list[dict[str, Any]]
    ) -> dict[str, Any]:
        """Store a calendar and its tasks (as built by calendar.build_tasks) atomically."""
        with self.connect() as conn:
            calendar_id = conn.execute(
                "INSERT INTO calendars (crop, variety, sow_date) VALUES (?, ?, ?)",
                (crop, variety, str(sow_date)),
            ).lastrowid
            self._write_tasks(conn, calendar_id, tasks)
            return self._calendars(conn, calendar_id)[0]

    def list_calendars(self) -> list[dict[str, Any]]:
        """Newest calendar first, each with its tasks in date order."""
        with self.connect() as conn:
            return self._calendars(conn)

    def get_calendar(self, calendar_id: int) -> dict[str, Any] | None:
        with self.connect() as conn:
            found = self._calendars(conn, calendar_id)
        return found[0] if found else None

    def update_calendar_dates(
        self, calendar_id: int, sow_date: date | str, tasks: list[dict[str, Any]]
    ) -> dict[str, Any]:
        """Apply recalculated tasks; tasks of a matching stage keep their ID and status."""
        with self.connect() as conn:
            updated = conn.execute(
                "UPDATE calendars SET sow_date = ? WHERE id = ?", (str(sow_date), calendar_id)
            )
            if updated.rowcount == 0:
                raise NotFound(f"calendar {calendar_id} not found")
            stages = json.dumps([task["stage"] for task in tasks])
            conn.execute(
                "DELETE FROM tasks WHERE calendar_id = ? "
                "AND stage NOT IN (SELECT value FROM json_each(?))",
                (calendar_id, stages),
            )
            self._write_tasks(conn, calendar_id, tasks)
            return self._calendars(conn, calendar_id)[0]

    def delete_calendar(self, calendar_id: int) -> None:
        with self.connect() as conn:
            if conn.execute("DELETE FROM calendars WHERE id = ?", (calendar_id,)).rowcount == 0:
                raise NotFound(f"calendar {calendar_id} not found")

    def set_task_status(self, task_id: int, status: str) -> None:
        with self.connect() as conn:
            updated = conn.execute("UPDATE tasks SET status = ? WHERE id = ?", (status, task_id))
            if updated.rowcount == 0:
                raise NotFound(f"task {task_id} not found")

    def reset(self) -> None:
        """Delete all user data."""
        with self.connect() as conn:
            for table in ("tasks", "calendars", "ledger", "profile"):
                conn.execute(f"DELETE FROM {table}")

    @staticmethod
    def _write_tasks(
        conn: sqlite3.Connection, calendar_id: int, tasks: list[dict[str, Any]]
    ) -> None:
        rows = [
            {
                **task,
                "calendar_id": calendar_id,
                "action": json.dumps(task["action"], ensure_ascii=False),
                "advice": json.dumps(task["advice"], ensure_ascii=False),
            }
            for task in tasks
        ]
        conn.executemany(UPSERT_TASK, rows)

    @staticmethod
    def _calendars(
        conn: sqlite3.Connection, calendar_id: int | None = None
    ) -> list[dict[str, Any]]:
        rows = conn.execute(
            "SELECT id, crop, variety, sow_date FROM calendars "
            "WHERE ?1 IS NULL OR id = ?1 ORDER BY id DESC",
            (calendar_id,),
        ).fetchall()
        calendars = []
        for row in rows:
            tasks = conn.execute(
                "SELECT id, stage, action, advice, target_date, window_start, window_end, status "
                "FROM tasks WHERE calendar_id = ? ORDER BY target_date, id",
                (row["id"],),
            ).fetchall()
            decoded = [
                {**task, "action": json.loads(task["action"]), "advice": json.loads(task["advice"])}
                for task in map(dict, tasks)
            ]
            calendars.append({**dict(row), "tasks": decoded})
        return calendars
