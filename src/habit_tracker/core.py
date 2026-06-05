from __future__ import annotations

import csv
import io
import sqlite3
from dataclasses import dataclass
from datetime import date, timedelta


@dataclass(frozen=True)
class Habit:
    id: int
    name: str
    created_at: str
    active: bool


@dataclass(frozen=True)
class Checkin:
    id: int
    habit_id: int
    checked_date: str
    created_at: str


@dataclass(frozen=True)
class OverviewStats:
    active_habits: int
    total_checkins: int
    recent_checkins: int
    completion_rate: float


@dataclass(frozen=True)
class HabitStats:
    habit: Habit
    streak: int
    total_checkins: int
    last_checkin: str | None


@dataclass(frozen=True)
class HabitHistory:
    habit: Habit
    streak: int
    total_checkins: int
    last_checkin: str | None
    checkins: list[Checkin]


def normalize_name(name: str) -> str:
    return " ".join(name.split()).strip()


def habit_from_row(row: sqlite3.Row) -> Habit:
    return Habit(
        id=int(row["id"]),
        name=str(row["name"]),
        created_at=str(row["created_at"]),
        active=bool(row["active"]),
    )


def checkin_from_row(row: sqlite3.Row) -> Checkin:
    return Checkin(
        id=int(row["id"]),
        habit_id=int(row["habit_id"]),
        checked_date=str(row["checked_date"]),
        created_at=str(row["created_at"]),
    )


def get_habit_by_name(
    conn: sqlite3.Connection,
    name: str,
    *,
    active_only: bool | None = None,
) -> Habit | None:
    normalized = normalize_name(name)
    if not normalized:
        return None

    query = "SELECT id, name, created_at, active FROM habits WHERE name = ? COLLATE NOCASE"
    params: tuple[object, ...] = (normalized,)
    if active_only is True:
        query += " AND active = 1"
    elif active_only is False:
        query += " AND active = 0"

    row = conn.execute(query, params).fetchone()
    if row is None:
        return None
    return habit_from_row(row)


def add_habit(conn: sqlite3.Connection, name: str) -> Habit:
    normalized = normalize_name(name)
    if not normalized:
        raise ValueError("Habit name cannot be empty")

    try:
        cursor = conn.execute("INSERT INTO habits (name) VALUES (?)", (normalized,))
        conn.commit()
    except sqlite3.IntegrityError as exc:
        raise ValueError(f"Habit already exists: {normalized}") from exc

    row = conn.execute(
        "SELECT id, name, created_at, active FROM habits WHERE id = ?",
        (cursor.lastrowid,),
    ).fetchone()
    if row is None:
        raise RuntimeError("Failed to load inserted habit")
    return habit_from_row(row)


def rename_habit(conn: sqlite3.Connection, old_name: str, new_name: str) -> Habit:
    normalized_old = normalize_name(old_name)
    normalized_new = normalize_name(new_name)

    if not normalized_old:
        raise ValueError("Current habit name cannot be empty")
    if not normalized_new:
        raise ValueError("New habit name cannot be empty")
    if normalized_old.casefold() == normalized_new.casefold():
        raise ValueError("New habit name must be different")

    habit = get_habit_by_name(conn, normalized_old, active_only=True)
    if habit is None:
        raise ValueError(f"Habit not found: {normalized_old}")

    try:
        conn.execute("UPDATE habits SET name = ? WHERE id = ?", (normalized_new, habit.id))
        conn.commit()
    except sqlite3.IntegrityError as exc:
        raise ValueError(f"Habit already exists: {normalized_new}") from exc

    row = conn.execute(
        "SELECT id, name, created_at, active FROM habits WHERE id = ?",
        (habit.id,),
    ).fetchone()
    if row is None:
        raise RuntimeError("Failed to load renamed habit")
    return habit_from_row(row)


def archive_habit(conn: sqlite3.Connection, name: str) -> Habit:
    normalized = normalize_name(name)
    if not normalized:
        raise ValueError("Habit name cannot be empty")

    habit = get_habit_by_name(conn, normalized, active_only=True)
    if habit is None:
        archived = get_habit_by_name(conn, normalized, active_only=False)
        if archived is not None:
            raise ValueError(f"Habit already archived: {normalized}")
        raise ValueError(f"Habit not found: {normalized}")

    conn.execute("UPDATE habits SET active = 0 WHERE id = ?", (habit.id,))
    conn.commit()

    row = conn.execute(
        "SELECT id, name, created_at, active FROM habits WHERE id = ?",
        (habit.id,),
    ).fetchone()
    if row is None:
        raise RuntimeError("Failed to load archived habit")
    return habit_from_row(row)


def list_habits(conn: sqlite3.Connection, *, active_only: bool = True) -> list[Habit]:
    query = "SELECT id, name, created_at, active FROM habits"
    if active_only:
        query += " WHERE active = 1 ORDER BY id ASC"
    else:
        query += " ORDER BY active DESC, id ASC"
    rows = conn.execute(query).fetchall()
    return [habit_from_row(row) for row in rows]


def mark_checkin(
    conn: sqlite3.Connection,
    habit_name: str,
    checked_date: str | None = None,
) -> Checkin:
    normalized = normalize_name(habit_name)
    if not normalized:
        raise ValueError("Habit name cannot be empty")

    habit = get_habit_by_name(conn, normalized, active_only=True)
    if habit is None:
        raise ValueError(f"Habit not found: {normalized}")

    effective_date = checked_date or date.today().isoformat()
    try:
        cursor = conn.execute(
            "INSERT INTO checkins (habit_id, checked_date) VALUES (?, ?)",
            (habit.id, effective_date),
        )
        conn.commit()
    except sqlite3.IntegrityError as exc:
        raise ValueError(f"Already checked in today: {normalized}") from exc

    row = conn.execute(
        "SELECT id, habit_id, checked_date, created_at FROM checkins WHERE id = ?",
        (cursor.lastrowid,),
    ).fetchone()
    if row is None:
        raise RuntimeError("Failed to load inserted check-in")
    return checkin_from_row(row)


def checkins_for_habit(conn: sqlite3.Connection, habit_id: int) -> list[Checkin]:
    rows = conn.execute(
        "SELECT id, habit_id, checked_date, created_at FROM checkins WHERE habit_id = ? ORDER BY checked_date ASC, id ASC",
        (habit_id,),
    ).fetchall()
    return [checkin_from_row(row) for row in rows]


def checkin_dates_for_habit(conn: sqlite3.Connection, habit_id: int) -> list[str]:
    return [checkin.checked_date for checkin in checkins_for_habit(conn, habit_id)]


def last_checkin_date(conn: sqlite3.Connection, habit_id: int) -> str | None:
    row = conn.execute(
        "SELECT checked_date FROM checkins WHERE habit_id = ? ORDER BY checked_date DESC, id DESC LIMIT 1",
        (habit_id,),
    ).fetchone()
    if row is None:
        return None
    return str(row["checked_date"])


def all_checkins(conn: sqlite3.Connection) -> list[tuple[Habit, Checkin]]:
    rows = conn.execute(
        """
        SELECT
            h.id AS habit_id,
            h.name AS habit_name,
            h.created_at AS habit_created_at,
            h.active AS habit_active,
            c.id AS checkin_id,
            c.checked_date,
            c.created_at AS checkin_created_at
        FROM checkins c
        JOIN habits h ON h.id = c.habit_id
        ORDER BY c.checked_date DESC, h.name ASC, c.id ASC
        """
    ).fetchall()

    result: list[tuple[Habit, Checkin]] = []
    for row in rows:
        habit = Habit(
            id=int(row["habit_id"]),
            name=str(row["habit_name"]),
            created_at=str(row["habit_created_at"]),
            active=bool(row["habit_active"]),
        )
        checkin = Checkin(
            id=int(row["checkin_id"]),
            habit_id=int(row["habit_id"]),
            checked_date=str(row["checked_date"]),
            created_at=str(row["checkin_created_at"]),
        )
        result.append((habit, checkin))
    return result


def consecutive_streak(date_strings: list[str]) -> int:
    unique_dates = sorted({date.fromisoformat(item) for item in date_strings}, reverse=True)
    if not unique_dates:
        return 0

    streak = 1
    current = unique_dates[0]
    for candidate in unique_dates[1:]:
        if current - timedelta(days=1) == candidate:
            streak += 1
            current = candidate
        else:
            break
    return streak


def get_overview(conn: sqlite3.Connection) -> OverviewStats:
    active_habits = int(
        conn.execute("SELECT COUNT(*) AS count FROM habits WHERE active = 1").fetchone()["count"]
    )
    total_checkins = int(conn.execute("SELECT COUNT(*) AS count FROM checkins").fetchone()["count"])
    recent_checkins = int(
        conn.execute(
            """
            SELECT COUNT(*) AS count
            FROM checkins
            WHERE checked_date >= date('now', '-29 day')
            """
        ).fetchone()["count"]
    )
    possible = active_habits * 30
    completion_rate = round((recent_checkins / possible) * 100, 1) if possible else 0.0
    return OverviewStats(
        active_habits=active_habits,
        total_checkins=total_checkins,
        recent_checkins=recent_checkins,
        completion_rate=completion_rate,
    )


def get_habit_stats(conn: sqlite3.Connection) -> list[HabitStats]:
    habits = sorted(list_habits(conn), key=lambda item: item.name.lower())
    stats: list[HabitStats] = []
    for habit in habits:
        dates = checkin_dates_for_habit(conn, habit.id)
        stats.append(
            HabitStats(
                habit=habit,
                streak=consecutive_streak(dates),
                total_checkins=len(dates),
                last_checkin=last_checkin_date(conn, habit.id),
            )
        )
    return stats


def get_habit_history(conn: sqlite3.Connection, name: str) -> HabitHistory:
    normalized = normalize_name(name)
    if not normalized:
        raise ValueError("Habit name cannot be empty")

    habit = get_habit_by_name(conn, normalized, active_only=None)
    if habit is None:
        raise ValueError(f"Habit not found: {normalized}")

    checkins = checkins_for_habit(conn, habit.id)
    streak = consecutive_streak([item.checked_date for item in checkins])
    last_checkin = checkins[-1].checked_date if checkins else None
    return HabitHistory(
        habit=habit,
        streak=streak,
        total_checkins=len(checkins),
        last_checkin=last_checkin,
        checkins=checkins,
    )


def export_markdown(conn: sqlite3.Connection) -> str:
    overview = get_overview(conn)
    habits = list_habits(conn, active_only=False)
    habit_stats = get_habit_stats(conn)
    checkins = all_checkins(conn)

    stats_map = {stat.habit.id: stat for stat in habit_stats}
    lines: list[str] = ["# Habit Tracker Export", ""]

    lines.append("## Overview")
    lines.append(f"- Active habits: {overview.active_habits}")
    lines.append(f"- Total check-ins: {overview.total_checkins}")
    lines.append(f"- Recent check-ins (30 days): {overview.recent_checkins}")
    lines.append(f"- Completion rate (30 days): {overview.completion_rate:.1f}%")
    lines.append("")

    lines.append("## Habits")
    if habits:
        for habit in habits:
            stat = stats_map.get(habit.id)
            streak = stat.streak if stat else 0
            total_checkins = stat.total_checkins if stat else 0
            last_checkin = stat.last_checkin if stat and stat.last_checkin else "—"
            status = "active" if habit.active else "archived"
            lines.append(
                f"- {habit.name} [{status}] (streak: {streak}, check-ins: {total_checkins}, last: {last_checkin})"
            )
    else:
        lines.append("- (none)")
    lines.append("")

    lines.append("## Check-ins")
    if checkins:
        for habit, checkin in checkins:
            lines.append(f"- {habit.name} — {checkin.checked_date}")
    else:
        lines.append("- (none)")
    lines.append("")
    return "\n".join(lines)


def export_csv(conn: sqlite3.Connection) -> str:
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "record_type",
        "habit_name",
        "status",
        "checked_date",
        "created_at",
        "streak",
        "total_checkins",
    ])

    stats_map = {stat.habit.id: stat for stat in get_habit_stats(conn)}
    for habit in list_habits(conn, active_only=False):
        stat = stats_map.get(habit.id)
        status = "active" if habit.active else "archived"
        writer.writerow([
            "habit",
            habit.name,
            status,
            "",
            habit.created_at,
            stat.streak if stat else 0,
            stat.total_checkins if stat else 0,
        ])

    for habit, checkin in all_checkins(conn):
        stat = stats_map.get(habit.id)
        status = "active" if habit.active else "archived"
        writer.writerow([
            "checkin",
            habit.name,
            status,
            checkin.checked_date,
            checkin.created_at,
            stat.streak if stat else 0,
            stat.total_checkins if stat else 0,
        ])

    return output.getvalue()
