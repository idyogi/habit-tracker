from __future__ import annotations

from habit_tracker.cli import app
from habit_tracker.db import get_connection


def test_remove_archives_habit_and_keeps_history(runner, temp_db_path):
    with get_connection() as conn:
        conn.execute("INSERT INTO habits (name) VALUES (?)", ("read 10 pages",))
        conn.execute("INSERT INTO checkins (habit_id, checked_date) VALUES (?, ?)", (1, "2026-06-01"))
        conn.commit()

    result = runner.invoke(app, ["remove", "read 10 pages"])
    assert result.exit_code == 0
    assert "Habit archived: read 10 pages" in result.stdout

    active_list = runner.invoke(app, ["list"])
    assert active_list.exit_code == 0
    assert "read 10 pages" not in active_list.stdout

    all_list = runner.invoke(app, ["list", "--all"])
    assert all_list.exit_code == 0
    assert "read 10 pages" in all_list.stdout
    assert "archived" in all_list.stdout.lower()

    history = runner.invoke(app, ["history", "read 10 pages"])
    assert history.exit_code == 0
    assert "Habit History" in history.stdout
    assert "2026-06-01" in history.stdout


def test_rename_habit_preserves_history(runner, temp_db_path):
    with get_connection() as conn:
        conn.execute("INSERT INTO habits (name) VALUES (?)", ("read 10 pages",))
        conn.execute("INSERT INTO checkins (habit_id, checked_date) VALUES (?, ?)", (1, "2026-06-01"))
        conn.commit()

    result = runner.invoke(app, ["rename", "read 10 pages", "read 20 pages"])
    assert result.exit_code == 0
    assert "Habit renamed: read 10 pages -> read 20 pages" in result.stdout

    listed = runner.invoke(app, ["list"])
    assert listed.exit_code == 0
    assert "read 20 pages" in listed.stdout
    assert "read 10 pages" not in listed.stdout

    history = runner.invoke(app, ["history", "read 20 pages"])
    assert history.exit_code == 0
    assert "2026-06-01" in history.stdout


def test_rename_to_existing_habit_fails(runner, temp_db_path):
    with get_connection() as conn:
        conn.execute("INSERT INTO habits (name) VALUES (?)", ("read 10 pages",))
        conn.execute("INSERT INTO habits (name) VALUES (?)", ("drink water",))
        conn.commit()

    result = runner.invoke(app, ["rename", "read 10 pages", "drink water"])
    assert result.exit_code == 1
    assert "already exists" in result.stdout.lower()
