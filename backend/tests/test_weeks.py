"""Unit tests for pure week-window and missing-data helpers."""

from backend.weeks import data_state, week_windows


def test_monday_anchor():
    w = week_windows("2026-12-21", "monday")
    assert w["Past"] == {"start": "2026-12-14", "end": "2026-12-20"}
    assert w["Current"] == {"start": "2026-12-21", "end": "2026-12-27"}
    assert w["Next"] == {"start": "2026-12-28", "end": "2027-01-03"}


def test_sunday_anchor():
    w = week_windows("2026-12-27", "monday")
    assert w["Current"] == {"start": "2026-12-21", "end": "2026-12-27"}
    assert w["Next"] == {"start": "2026-12-28", "end": "2027-01-03"}


def test_year_boundary():
    w = week_windows("2026-12-31", "monday")
    assert w["Current"] == {"start": "2026-12-28", "end": "2027-01-03"}
    assert w["Next"] == {"start": "2027-01-04", "end": "2027-01-10"}


def test_stale_checked_before_empty():
    state, msg = data_state("2026-12-23", "2026-12-28", 0)
    assert state == "stale"
    assert msg == "Data not updated since 2026-12-23"


def test_no_data_inside_coverage():
    state, msg = data_state("2026-12-23", "2026-12-14", 0)
    assert state == "no_data"
    assert msg == "No data for this period"
