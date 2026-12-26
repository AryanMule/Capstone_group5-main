"""Read-only SQLite access helper with strict whitelist enforcement."""

from __future__ import annotations

import re
import sqlite3
from contextlib import contextmanager
from typing import Any, Iterator

from backend.config import ALLOWED_SOURCES, DB_URI

_FORBIDDEN_RE = re.compile(r"\bcopilot_cost\b", re.IGNORECASE)
_FROM_JOIN_RE = re.compile(r"\b(?:FROM|JOIN)\s+([a-zA-Z_][a-zA-Z0-9_]*)", re.IGNORECASE)


def assert_allowed_sql(sql: str) -> None:
    """Reject any query referencing `copilot_cost` or a non-whitelisted table/view."""
    if _FORBIDDEN_RE.search(sql):
        raise ValueError("Direct access to copilot_cost is forbidden; use v_cost_daily.")
    for target in _FROM_JOIN_RE.findall(sql):
        if target.lower() not in {s.lower() for s in ALLOWED_SOURCES}:
            raise ValueError(f"Source '{target}' is not in ALLOWED_SOURCES whitelist.")


@contextmanager
def get_conn() -> Iterator[sqlite3.Connection]:
    """Open cleaned_data/newspaper.db in strict read-only mode."""
    conn = sqlite3.connect(DB_URI, uri=True, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def fetch_all(conn: sqlite3.Connection, sql: str, params: tuple[Any, ...] = ()) -> list[dict[str, Any]]:
    assert_allowed_sql(sql)
    cur = conn.execute(sql, params)
    return [dict(r) for r in cur.fetchall()]


def fetch_one(conn: sqlite3.Connection, sql: str, params: tuple[Any, ...] = ()) -> dict[str, Any] | None:
    assert_allowed_sql(sql)
    cur = conn.execute(sql, params)
    row = cur.fetchone()
    return dict(row) if row is not None else None
