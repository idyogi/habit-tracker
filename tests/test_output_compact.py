from __future__ import annotations

from habit_tracker.cli import app
from habit_tracker.db import get_connection


def test_stats_output_is_compact(runner, temp_db_path):
    with get_connection() as conn:
        conn.execute("INSERT INTO habits (name) VALUES (?)", ("read 10 pages",))
        conn.execute("INSERT INTO habits (name) VALUES (?)", ("drink water",))
        conn.execute(
            "INSERT INTO checkins (habit_id, checked_date) VALUES (?, ?)",
            (1, "2026-06-01"),
        )
        conn.execute(
            "INSERT INTO checkins (habit_id, checked_date) VALUES (?, ?)",
            (1, "2026-06-02"),
        )
        conn.execute(
            "INSERT INTO checkins (habit_id, checked_date) VALUES (?, ?)",
            (2, "2026-06-01"),
        )
        conn.commit()

    result = runner.invoke(app, ["stats"])
    assert result.exit_code == 0
    assert "Summary: active=2 total=3 recent=3 rate=5.0%" in result.stdout
    assert "Active habits:" not in result.stdout
    assert "Recent check-ins (30 days):" not in result.stdout
    assert "Completion rate (30 days):" not in result.stdout
    assert "drink water" in result.stdout
    assert "read 10 pages" in result.stdout


def test_history_output_is_compact(runner, temp_db_path):
    with get_connection() as conn:
        conn.execute("INSERT INTO habits (name) VALUES (?)", ("read 10 pages",))
        conn.execute(
            "INSERT INTO checkins (habit_id, checked_date) VALUES (?, ?)",
            (1, "2026-06-01"),
        )
        conn.commit()

    result = runner.invoke(app, ["history", "read 10 pages"])
    assert result.exit_code == 0
    assert "Summary: status=active streak=1 checks=1 last=2026-06-01" in result.stdout
    assert "Habit: read 10 pages" in result.stdout
    assert "Total check-ins:" not in result.stdout
    assert "Last check-in:" not in result.stdout
    assert "Created At" not in result.stdout
    assert "2026-06-01" in result.stdout
