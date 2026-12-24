"""Separate storage for each visitor of a public demo.

There is no login. The browser makes a random ID and sends it with every request; only its hash is
used, as a file name. On a farmer's own device this module is not used: there is one database.
"""

import hashlib
import threading
import time
from pathlib import Path

from kisan_sathi.db import Database

KEEP_SECONDS = 24 * 3600
MAX_VISITORS = 2000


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
            if not db.path.exists():
                db.init()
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
