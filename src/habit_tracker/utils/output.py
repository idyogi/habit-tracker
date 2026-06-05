from __future__ import annotations

from pathlib import Path
from collections.abc import Iterable

from rich.console import Console

console = Console()


def display_path(path: Path) -> str:
    resolved = path.expanduser()
    try:
        rel = resolved.resolve().relative_to(Path.cwd().resolve())
        text = rel.as_posix()
    except Exception:
        try:
            home_rel = resolved.resolve().relative_to(Path.home().resolve())
            text = f"~/{home_rel.as_posix()}"
        except Exception:
            text = resolved.name if resolved.name else str(resolved)

    if len(text) > 40:
        return f"…/{resolved.name}"
    return text


def summary_line(items: Iterable[tuple[str, object]]) -> str:
    return "Summary: " + " ".join(f"{key}={value}" for key, value in items)


def success(message: str) -> None:
    console.print(f"✓ {message}")


def error(message: str) -> None:
    console.print(f"✗ {message}")


def warning(message: str) -> None:
    console.print(f"! {message}")
