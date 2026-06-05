from __future__ import annotations

from datetime import date

from habit_tracker.cli import app
from habit_tracker.db import get_connection


def test_add_habit(runner, temp_db_path):
    result = runner.invoke(app, ["add", "read 10 pages"])
    assert result.exit_code == 0
    assert "Habit added: read 10 pages" in result.stdout

    with get_connection() as conn:
        row = conn.execute(
            "SELECT name FROM habits WHERE name = ?",
            ("read 10 pages",),
        ).fetchone()
    assert row is not None
    assert row["name"] == "read 10 pages"


def test_add_duplicate_habit_fails(runner, temp_db_path):
    first = runner.invoke(app, ["add", "read 10 pages"])
    assert first.exit_code == 0

    second = runner.invoke(app, ["add", "read 10 pages"])
    assert second.exit_code == 1
    assert "Habit already exists: read 10 pages" in second.stdout


def test_add_empty_habit_fails(runner, temp_db_path):
    result = runner.invoke(app, ["add", "   "])
    assert result.exit_code == 1
    assert "Habit name cannot be empty" in result.stdout


def test_list_habits(runner, temp_db_path):
    with get_connection() as conn:
        conn.execute("INSERT INTO habits (name) VALUES (?)", ("read 10 pages",))
        conn.execute("INSERT INTO habits (name) VALUES (?)", ("drink water",))
        conn.commit()

    result = runner.invoke(app, ["list"])
    assert result.exit_code == 0
    assert "read 10 pages" in result.stdout
    assert "drink water" in result.stdout


def test_done_creates_checkin(runner, temp_db_path):
    with get_connection() as conn:
        conn.execute("INSERT INTO habits (name) VALUES (?)", ("read 10 pages",))
        conn.commit()

    result = runner.invoke(app, ["done", "read 10 pages"])
    assert result.exit_code == 0
    assert "Checked in: read 10 pages" in result.stdout

    today = date.today().isoformat()
    with get_connection() as conn:
        row = conn.execute(
            """
            SELECT c.checked_date
            FROM checkins c
            JOIN habits h ON h.id = c.habit_id
            WHERE h.name = ? AND c.checked_date = ?
            """,
            ("read 10 pages", today),
        ).fetchone()
    assert row is not None
    assert row["checked_date"] == today


def test_done_twice_same_day_fails(runner, temp_db_path):
    with get_connection() as conn:
        conn.execute("INSERT INTO habits (name) VALUES (?)", ("read 10 pages",))
        conn.commit()

    first = runner.invoke(app, ["done", "read 10 pages"])
    assert first.exit_code == 0

    second = runner.invoke(app, ["done", "read 10 pages"])
    assert second.exit_code == 1
    assert "Already checked in today: read 10 pages" in second.stdout
