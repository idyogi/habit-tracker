from __future__ import annotations

from habit_tracker.cli import app
from habit_tracker.db import get_connection


def test_export_markdown_stdout(runner, temp_db_path):
    with get_connection() as conn:
        conn.execute("INSERT INTO habits (name) VALUES (?)", ("read 10 pages",))
        conn.execute(
            "INSERT INTO checkins (habit_id, checked_date) VALUES (?, ?)",
            (1, "2026-06-05"),
        )
        conn.commit()

    result = runner.invoke(app, ["export", "--format", "markdown"])
    assert result.exit_code == 0
    assert "# Habit Tracker Export" in result.stdout
    assert "read 10 pages" in result.stdout
    assert "[active]" in result.stdout
    assert "2026-06-05" in result.stdout


def test_export_csv_to_file(runner, temp_db_path, tmp_path):
    with get_connection() as conn:
        conn.execute("INSERT INTO habits (name) VALUES (?)", ("drink water",))
        conn.commit()

    out_file = tmp_path / "export.csv"
    result = runner.invoke(app, ["export", "--format", "csv", "--output", str(out_file)])
    assert result.exit_code == 0
    assert out_file.exists()

    content = out_file.read_text(encoding="utf-8")
    assert "record_type,habit_name,status,checked_date,created_at,streak,total_checkins" in content
    assert "habit,drink water,active,," in content
