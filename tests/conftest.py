from __future__ import annotations

import pytest
from typer.testing import CliRunner

from habit_tracker.cli import app
from habit_tracker.db import init_db


@pytest.fixture
def runner() -> CliRunner:
    return CliRunner()


@pytest.fixture
def temp_db_path(tmp_path, monkeypatch):
    db_path = tmp_path / "habit_tracker.db"
    monkeypatch.setenv("HABIT_TRACKER_DB_PATH", str(db_path))
    init_db()
    return db_path


@pytest.fixture
def cli_app():
    return app
