from __future__ import annotations

from habit_tracker.db import get_connection


def test_init_db_creates_tables(temp_db_path):
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name"
        ).fetchall()
    names = {row[0] for row in rows}
    assert {"checkins", "habits"}.issubset(names)
