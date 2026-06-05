from __future__ import annotations

import os
from pathlib import Path

APP_DIR_NAME = ".habit-tracker"
DB_FILENAME = "habit_tracker.db"
DEFAULT_DB_PATH = Path.home() / APP_DIR_NAME / DB_FILENAME


def get_db_path() -> Path:
    override = os.getenv("HABIT_TRACKER_DB_PATH")
    if override:
        return Path(override).expanduser()
    return DEFAULT_DB_PATH


def get_app_dir() -> Path:
    return get_db_path().parent
