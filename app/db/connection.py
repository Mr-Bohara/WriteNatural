"""SQLite connection helpers.

Build step 1 only needs a connection factory and an availability check for
the health endpoint. Tables and migrations arrive in build step 7.
"""

from __future__ import annotations

import sqlite3
from pathlib import Path


def connect(db_path: str | Path) -> sqlite3.Connection:
    """Open a SQLite connection with the project's standard pragmas."""
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path, timeout=5.0)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def is_available(db_path: str | Path) -> bool:
    """Return True when the database file can be opened and queried."""
    connection: sqlite3.Connection | None = None
    try:
        connection = connect(db_path)
        connection.execute("SELECT 1").fetchone()
    except (sqlite3.Error, OSError):
        return False
    finally:
        if connection is not None:
            connection.close()
    return True
