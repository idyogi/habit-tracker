from __future__ import annotations

from pathlib import Path

import typer
from rich.table import Table

from habit_tracker.core import (
    add_habit,
    archive_habit,
    export_csv,
    export_markdown,
    get_habit_history,
    get_habit_stats,
    get_overview,
    list_habits,
    mark_checkin,
    rename_habit,
)
from habit_tracker.db import get_connection, init_db
from habit_tracker.utils.output import console, display_path, error, success, summary_line, warning

app = typer.Typer(add_completion=False, help="Minimal CLI habit tracker")


@app.callback()
def main() -> None:
    init_db()


@app.command()
def add(name: str) -> None:
    with get_connection() as conn:
        try:
            habit = add_habit(conn, name)
        except ValueError as exc:
            error(str(exc))
            raise typer.Exit(code=1) from exc
    success(f"Habit added: {habit.name}")


@app.command(name="list")
def list_command(
    show_all: bool = typer.Option(False, "--all", help="Show archived habits too"),
) -> None:
    with get_connection() as conn:
        habits = list_habits(conn, active_only=not show_all)

    if not habits:
        warning("No habits found")
        return

    table = Table(title="Habits")
    table.add_column("#", justify="right")
    table.add_column("Name", overflow="ellipsis")
    if show_all:
        table.add_column("Status")
    table.add_column("Created")

    for idx, habit in enumerate(habits, start=1):
        if show_all:
            status = "active" if habit.active else "archived"
            table.add_row(str(idx), habit.name, status, habit.created_at)
        else:
            table.add_row(str(idx), habit.name, habit.created_at)

    console.print(table)


@app.command()
def done(name: str) -> None:
    with get_connection() as conn:
        try:
            checkin = mark_checkin(conn, name)
        except ValueError as exc:
            error(str(exc))
            raise typer.Exit(code=1) from exc
    success(f"Checked in: {name.strip()} ({checkin.checked_date})")


@app.command()
def remove(name: str) -> None:
    with get_connection() as conn:
        try:
            habit = archive_habit(conn, name)
        except ValueError as exc:
            error(str(exc))
            raise typer.Exit(code=1) from exc
    success(f"Habit archived: {habit.name}")


@app.command()
def rename(old_name: str, new_name: str) -> None:
    with get_connection() as conn:
        try:
            habit = rename_habit(conn, old_name, new_name)
        except ValueError as exc:
            error(str(exc))
            raise typer.Exit(code=1) from exc
    success(f"Habit renamed: {old_name.strip()} -> {habit.name}")


@app.command()
def history(name: str) -> None:
    with get_connection() as conn:
        try:
            history_data = get_habit_history(conn, name)
        except ValueError as exc:
            error(str(exc))
            raise typer.Exit(code=1) from exc

    status = "active" if history_data.habit.active else "archived"
    console.print("[bold]Habit History[/bold]")
    console.print(f"Habit: {history_data.habit.name}")
    console.print(
        summary_line(
            [
                ("status", status),
                ("streak", history_data.streak),
                ("checks", history_data.total_checkins),
                ("last", history_data.last_checkin or "—"),
            ]
        )
    )
    console.print("")

    if not history_data.checkins:
        warning("No check-ins found")
        return

    table = Table(title="Check-ins")
    table.add_column("#", justify="right")
    table.add_column("Date")
    for idx, checkin in enumerate(history_data.checkins, start=1):
        table.add_row(str(idx), checkin.checked_date)
    console.print(table)


@app.command()
def stats() -> None:
    with get_connection() as conn:
        overview = get_overview(conn)
        habit_stats = get_habit_stats(conn)

    console.print("[bold]Habit Stats[/bold]")
    console.print(
        summary_line(
            [
                ("active", overview.active_habits),
                ("total", overview.total_checkins),
                ("recent", overview.recent_checkins),
                ("rate", f"{overview.completion_rate:.1f}%"),
            ]
        )
    )
    console.print("")

    if not habit_stats:
        warning("No habits found")
        return

    table = Table(title="Streaks")
    table.add_column("Habit", overflow="ellipsis")
    table.add_column("Streak", justify="right")
    table.add_column("Checks", justify="right")
    table.add_column("Last")
    for item in habit_stats:
        table.add_row(
            item.habit.name,
            str(item.streak),
            str(item.total_checkins),
            item.last_checkin or "—",
        )
    console.print(table)


@app.command()
def export(
    format: str = typer.Option("markdown", "--format", "-f", case_sensitive=False),
    output: Path | None = typer.Option(None, "--output", "-o"),
) -> None:
    normalized = format.strip().lower()
    if normalized not in {"markdown", "csv"}:
        error("Format must be 'markdown' or 'csv'")
        raise typer.Exit(code=1)

    with get_connection() as conn:
        if normalized == "markdown":
            data = export_markdown(conn)
        else:
            data = export_csv(conn)

    if output is not None:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(data, encoding="utf-8")
        success(f"Exported to {display_path(output)}")
    else:
        console.print(data, markup=False)


if __name__ == "__main__":
    app()
