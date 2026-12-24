"""Separate storage for each visitor of a public demo.

There is no login. The browser makes a random ID and sends it with every request; only its hash is
used, as a file name. On a farmer's own device this module is not used: there is one database.
"""

import hashlib
import threading
import time
from datetime import date, timedelta
from pathlib import Path

from kisan_sathi import calendar
from kisan_sathi.db import SAMPLE, Database

KEEP_SECONDS = 24 * 3600
# Made-up ledger entries, so that a visitor sees a used ledger: days ago, type, item, quantity,
# unit, rupees. The page marks them as samples.
SAMPLES = [
    (75, "purchase", "Seed potato", 8, "quintal", 12000),
    (58, "purchase", "Wheat seed", 40, "kg", 1800),
    (55, "purchase", "DAP", 2, "bag", 2700),
    (40, "purchase", "Diesel for the pump", 15, "litre", 1350),
    (30, "purchase", "Urea", 3, "bag", 800),
    (12, "sale", "Potato", 12, "quintal", 14400),
    (4, "sale", "Potato", 18, "quintal", 22500),
]
MAX_VISITORS = 2000
SAMPLE_FIELD_AGE = 23  # days: the sample wheat is due its first irrigation


def add_samples(db: Database) -> None:
    """Fill a new visitor's ledger and farm with samples, dated relative to today."""
    for days, *entry in SAMPLES:
        db.add_ledger_entry(date.today() - timedelta(days=days), *entry, created_at=SAMPLE)
    sown = date.today() - timedelta(days=SAMPLE_FIELD_AGE)
    tasks = calendar.build_tasks("wheat", sown)
    field = db.add_calendar("wheat", "", sown, tasks, area=2, area_unit="acre", sample=True)
    db.set_task_status(field["tasks"][0]["id"], "done")  # the sowing itself


class Visitors:
    """One small SQLite file per visitor, deleted after a day without use."""

    def __init__(self, folder: Path) -> None:
        self.folder = folder
        self._lock = threading.Lock()
        folder.mkdir(parents=True, exist_ok=True)

    def database(self, visitor_id: str) -> Database:
        """Return this visitor's database, creating it on the first request."""
        name = hashlib.sha256(visitor_id.encode()).hexdigest()[:32]
        db = Database(self.folder / f"{name}.db")
        with self._lock:
            self._prune()
            fresh = not db.path.exists()
            db.init()  # also adds newer columns to a database made by an earlier version
            if fresh:
                add_samples(db)
            db.path.touch()  # marks the visit
        return db

    def _prune(self) -> None:
        newest_first = sorted(
            ((path.stat().st_mtime, path) for path in self.folder.glob("*.db")), reverse=True
        )
        cutoff = time.time() - KEEP_SECONDS
        for position, (visited, path) in enumerate(newest_first):
            if visited < cutoff or position >= MAX_VISITORS:
                for suffix in ("", "-wal", "-shm"):
                    path.with_name(path.name + suffix).unlink(missing_ok=True)
