"""Grounding and safety tests for the Day 1 DevOps Newspaper backend."""

import pytest

from backend.db import assert_allowed_sql, fetch_one, get_conn
from backend.newspaper import build_devops_newspaper


def test_copilot_cost_forbidden():
    with pytest.raises(ValueError):
        assert_allowed_sql("SELECT SUM(gross_usd) FROM copilot_cost")


def test_non_whitelisted_table_forbidden():
    with pytest.raises(ValueError):
        assert_allowed_sql("SELECT * FROM work_item")


def test_cost_total_uses_v_cost_daily():
    with get_conn() as conn:
        row = fetch_one(conn, "SELECT ROUND(SUM(gross_usd), 2) AS g FROM v_cost_daily")
    assert row is not None
    assert row["g"] == 79105.14


def test_every_number_has_source_and_state():
    data = build_devops_newspaper(team="QuickLedger", as_of="2026-12-23")
    for ed_name, ed in data["editions"].items():
        for num in ed["numbers"]:
            assert num["state"] in ("ok", "stale", "no_data")
            assert num["source"]["view_or_table"]
            if num["state"] != "ok":
                assert num["value"] is None, f"{ed_name}.{num['id']} has non-null value when state={num['state']}"


def test_matches_v_devops_cost_and_usage():
    data = build_devops_newspaper(team="QuickLedger", as_of="2026-12-23")
    with get_conn() as conn:
        for ed_name in ("Past", "Current"):
            v_cost = fetch_one(
                conn,
                "SELECT ROUND(SUM(gross_usd), 2) AS g FROM v_devops_copilot_cost WHERE edition = ?",
                (ed_name,),
            )["g"]
            n_cost = next(n for n in data["editions"][ed_name]["numbers"] if n["id"] == "copilot_gross_usd")["value"]
            assert n_cost == v_cost
