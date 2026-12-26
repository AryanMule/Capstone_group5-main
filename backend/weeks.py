"""Pure week-window calculation and missing-data status helpers."""

from __future__ import annotations

import datetime as dt

_WEEKDAY_MAP = {
    "monday": 0,
    "tuesday": 1,
    "wednesday": 2,
    "thursday": 3,
    "friday": 4,
    "saturday": 5,
    "sunday": 6,
}


def parse_iso_date(value: str) -> dt.date:
    """Parse a strict YYYY-MM-DD date string or raise ValueError."""
    if not isinstance(value, str):
        raise ValueError("Date must be a YYYY-MM-DD string.")
    parsed = dt.date.fromisoformat(value.strip())
    return parsed


def week_windows(as_of: str | dt.date, week_start: str = "monday") -> dict[str, dict[str, str]]:
    """Return Past, Current, and Next week windows (inclusive start/end ISO dates)."""
    anchor = parse_iso_date(as_of) if isinstance(as_of, str) else as_of
    start_wd = _WEEKDAY_MAP.get(week_start.strip().lower(), 0)
    days_since_start = (anchor.weekday() - start_wd) % 7
    cur_start = anchor - dt.timedelta(days=days_since_start)
    cur_end = cur_start + dt.timedelta(days=6)
    return {
        "Past": {
            "start": (cur_start - dt.timedelta(days=7)).isoformat(),
            "end": (cur_end - dt.timedelta(days=7)).isoformat(),
        },
        "Current": {
            "start": cur_start.isoformat(),
            "end": cur_end.isoformat(),
        },
        "Next": {
            "start": (cur_start + dt.timedelta(days=7)).isoformat(),
            "end": (cur_end + dt.timedelta(days=7)).isoformat(),
        },
    }


def data_state(latest_date: str | None, week_start: str, row_count: int) -> tuple[str, str]:
    """Apply the stale rule FIRST, then the empty rule.

    Returns (state, message) where state in {"ok", "stale", "no_data"}.
    """
    if latest_date is None:
        return ("no_data", "No data for this period")
    if latest_date < week_start:
        return ("stale", f"Data not updated since {latest_date}")
    if row_count == 0:
        return ("no_data", "No data for this period")
    return ("ok", "")
