"""Data assembly for the Day 1 DevOps Newspaper API (strictly read-only)."""

from __future__ import annotations

import statistics
from collections import Counter
from typing import Any

from backend.config import DEFAULT_DEVOPS_TEAM, MAX_ROW_REFS, MAX_SOURCE_ROWS
from backend.db import fetch_all, fetch_one, get_conn
from backend.rules import evaluate_pr_attention
from backend.weeks import data_state, parse_iso_date, week_windows


def _refs(rows: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], int]:
    capped = [
        {
            "source_file": r.get("source_file"),
            "source_sheet": r.get("source_sheet"),
            "source_row": r.get("source_row"),
        }
        for r in rows[:MAX_ROW_REFS]
    ]
    return capped, len(rows)


def _median_or_none(values: list[float | int | None]) -> float | None:
    clean = [float(v) for v in values if v is not None]
    if not clean:
        return None
    return round(statistics.median(clean), 2)


def get_settings(conn) -> dict[str, str]:
    rows = fetch_all(conn, "SELECT key, value FROM settings")
    return {r["key"]: r["value"] for r in rows}


def get_teams_with_prs(conn) -> list[str]:
    rows = fetch_all(
        conn,
        "SELECT DISTINCT team_name FROM pull_request WHERE team_name IS NOT NULL ORDER BY team_name",
    )
    return [r["team_name"] for r in rows]


def get_data_quality(conn) -> dict[str, Any]:
    rows = fetch_all(
        conn,
        "SELECT id, severity, rule, source_file, source_sheet, source_row, entity_id, message "
        "FROM load_issue ORDER BY severity, rule, id",
    )
    counts = Counter((r["rule"], r["severity"]) for r in rows)
    summary = [
        {"rule": rule, "severity": sev, "count": cnt}
        for (rule, sev), cnt in sorted(counts.items(), key=lambda x: (-x[1], x[0][0]))
    ]
    grouped: dict[str, list[dict[str, Any]]] = {}
    for r in rows:
        grouped.setdefault(r["rule"], []).append(r)
    return {"total": len(rows), "summary": summary, "by_rule": grouped}


def get_freshness_list(conn) -> list[dict[str, Any]]:
    rows = fetch_all(
        conn,
        "SELECT dataset, grain, earliest_date, latest_date, row_count, notes, source_file "
        "FROM source_freshness ORDER BY dataset",
    )
    mpa = fetch_one(
        conn,
        "SELECT MIN(day_date) AS mn, MAX(day_date) AS mx, COUNT(*) AS cnt, MAX(source_file) AS sf "
        "FROM merged_pr_activity",
    )
    if mpa and mpa.get("mx"):
        rows.append(
            {
                "dataset": "commits (merged PR activity)",
                "grain": "daily",
                "earliest_date": mpa["mn"],
                "latest_date": mpa["mx"],
                "row_count": mpa["cnt"],
                "notes": "Daily merged PR activity date range",
                "source_file": mpa["sf"],
            }
        )
    return rows


def get_latest_dates(conn) -> dict[str, str | None]:
    pr_l = fetch_one(conn, "SELECT MAX(date(COALESCE(merged_at, created_at))) AS d FROM pull_request")
    cm_l = fetch_one(conn, "SELECT MAX(day_date) AS d FROM merged_pr_activity")
    cp_l = fetch_one(conn, "SELECT MAX(day_date) AS d FROM copilot_model_day")
    co_l = fetch_one(conn, "SELECT MAX(day_date) AS d FROM v_cost_daily")
    sp_l = fetch_one(conn, "SELECT MAX(end_date) AS d FROM sprint")
    return {
        "pull_request": pr_l["d"] if pr_l else None,
        "merged_pr_activity": cm_l["d"] if cm_l else None,
        "copilot_model_day": cp_l["d"] if cp_l else None,
        "v_cost_daily": co_l["d"] if co_l else None,
        "sprint": sp_l["d"] if sp_l else None,
    }


def _make_number(
    number_id: str,
    label: str,
    value: float | int | None,
    unit: str,
    state: str,
    message: str,
    scope: str,
    view_or_table: str,
    calculation: str,
    filters: str,
    latest_date: str | None,
    rows: list[dict[str, Any]],
) -> dict[str, Any]:
    row_refs, row_ref_count = _refs(rows)
    return {
        "id": number_id,
        "label": label,
        "value": value if state == "ok" else None,
        "unit": unit,
        "state": state,
        "message": message,
        "scope": scope,
        "source": {
            "view_or_table": view_or_table,
            "calculation": calculation,
            "filters": filters,
            "latest_date": latest_date,
            "row_refs": row_refs,
            "row_ref_count": row_ref_count,
        },
    }


def build_meta() -> dict[str, Any]:
    with get_conn() as conn:
        cfg = get_settings(conn)
        teams = get_teams_with_prs(conn)
        freshness = get_freshness_list(conn)
        dq = get_data_quality(conn)
        return {
            "as_of_date": cfg.get("as_of_date", "2026-12-23"),
            "week_start": cfg.get("week_start", "monday"),
            "default_team": DEFAULT_DEVOPS_TEAM,
            "teams_with_prs": teams,
            "freshness": freshness,
            "data_quality": {"total": dq["total"], "summary": dq["summary"]},
        }


def build_devops_newspaper(team: str | None = None, as_of: str | None = None) -> dict[str, Any]:
    with get_conn() as conn:
        cfg = get_settings(conn)
        week_start = cfg.get("week_start", "monday")
        as_of_date = as_of or cfg.get("as_of_date", "2026-12-23")
        # Validate date strictly
        parse_iso_date(as_of_date)

        team_name = (team or DEFAULT_DEVOPS_TEAM).strip()
        teams_with_prs = get_teams_with_prs(conn)
        team_has_pr_data = any(t.lower() == team_name.lower() for t in teams_with_prs)

        team_repos_rows = fetch_all(
            conn,
            "SELECT repo FROM team_repo WHERE lower(team_name) = lower(?) ORDER BY repo",
            (team_name,),
        )
        team_repos = [r["repo"] for r in team_repos_rows]

        latest = get_latest_dates(conn)
        windows = week_windows(as_of_date, week_start)
        freshness = get_freshness_list(conn)
        dq = get_data_quality(conn)

        # Open PRs (team-scoped)
        open_prs = fetch_all(
            conn,
            "SELECT * FROM pull_request WHERE lower(team_name) = lower(?) AND state = 'open' ORDER BY created_at",
            (team_name,),
        )

        # Human reviewers lookup (exclude bots per Rule 8)
        reviewer_rows = fetch_all(
            conn,
            "SELECT pull_request_id, reviewer_login FROM pr_reviewer WHERE is_bot = 0 ORDER BY reviewer_login",
        )
        human_reviewers_by_pr: dict[int, list[str]] = {}
        for rr in reviewer_rows:
            human_reviewers_by_pr.setdefault(rr["pull_request_id"], []).append(rr["reviewer_login"])

        editions: dict[str, Any] = {}
        for edition in ("Past", "Current", "Next"):
            w = windows[edition]
            ws, we = w["start"], w["end"]

            # 1. Pull requests
            merged_prs = fetch_all(
                conn,
                "SELECT * FROM pull_request "
                "WHERE lower(team_name) = lower(?) AND is_merged = 1 "
                "AND date(merged_at) BETWEEN ? AND ? ORDER BY merged_at",
                (team_name, ws, we),
            )
            opened_prs = fetch_all(
                conn,
                "SELECT * FROM pull_request "
                "WHERE lower(team_name) = lower(?) "
                "AND date(created_at) BETWEEN ? AND ? ORDER BY created_at",
                (team_name, ws, we),
            )

            for pr in merged_prs + opened_prs + open_prs:
                pr["human_reviewers"] = human_reviewers_by_pr.get(pr["id"], [])

            if not team_has_pr_data:
                pr_state, pr_msg = "no_data", "No pull request data for this team"
            else:
                pr_state, pr_msg = data_state(latest["pull_request"], ws, len(merged_prs) + len(opened_prs))

            med_ct = _median_or_none([p["cycle_time_hrs"] for p in merged_prs])
            ct_state = pr_state if (pr_state != "ok" or med_ct is not None) else "no_data"
            ct_msg = pr_msg if pr_state != "ok" else ("" if med_ct is not None else "No data for this period")

            large_prs = [p for p in merged_prs if p.get("flag_large_pr") == 1]
            self_prs = [p for p in merged_prs if p.get("flag_self_merged") == 1]
            no_appr_prs = [p for p in merged_prs if p.get("flag_merged_no_approval") == 1]

            # 2. Commits (merged PR activity, team repos via team_repo)
            if team_repos:
                placeholders = ",".join(["?"] * len(team_repos))
                commits_rows = fetch_all(
                    conn,
                    f"SELECT * FROM merged_pr_activity "
                    f"WHERE repo IN ({placeholders}) AND day_date BETWEEN ? AND ? ORDER BY day_date",
                    tuple(team_repos) + (ws, we),
                )
            else:
                commits_rows = []

            if latest["merged_pr_activity"] and latest["merged_pr_activity"] < ws:
                cm_state, cm_msg = "stale", f"Data not updated since {latest['merged_pr_activity']}"
            elif not commits_rows:
                cm_state, cm_msg = "no_data", "No commits recorded for this team" if not team_repos or len(commits_rows) == 0 else "No data for this period"
            else:
                cm_state, cm_msg = "ok", ""

            # 3. Copilot usage (org level)
            copilot_rows = fetch_all(
                conn,
                "SELECT * FROM copilot_model_day WHERE day_date BETWEEN ? AND ? ORDER BY day_date",
                (ws, we),
            )
            cp_state, cp_msg = data_state(latest["copilot_model_day"], ws, len(copilot_rows))
            cp_inter = sum(r.get("interactions") or 0 for r in copilot_rows)
            cp_gen = sum(r.get("code_generations") or 0 for r in copilot_rows)

            # 4. Copilot cost (org level, ONLY v_cost_daily)
            cost_rows = fetch_all(
                conn,
                "SELECT * FROM v_cost_daily WHERE day_date BETWEEN ? AND ? ORDER BY day_date",
                (ws, we),
            )
            co_state, co_msg = data_state(latest["v_cost_daily"], ws, len(cost_rows))
            gross_usd = round(sum(r.get("gross_usd") or 0.0 for r in cost_rows), 2)

            # 5. Flow (sprint-level overlapping the week; NEVER merge multiple sprints)
            if edition == "Next":
                overlapping_sprints = []
                flow_sprints = []
                flow_rows = []
            else:
                overlapping_sprints = fetch_all(
                    conn,
                    "SELECT DISTINCT sprint_name, start_date, end_date FROM sprint "
                    "WHERE start_date IS NOT NULL AND end_date IS NOT NULL "
                    "AND start_date <= ? AND end_date >= ? "
                    "ORDER BY start_date",
                    (we, ws),
                )
                flow_sprints = []
                flow_rows = []
                for sp in overlapping_sprints:
                    sp_rows = fetch_all(
                        conn,
                        "SELECT * FROM flow "
                        "WHERE lower(team_name) = lower(?) AND sprint_name = ? "
                        "ORDER BY id",
                        (team_name, sp["sprint_name"]),
                    )
                    flow_rows.extend(sp_rows)
                    flow_sprints.append(
                        {
                            "sprint_name": sp["sprint_name"],
                            "start_date": sp["start_date"],
                            "end_date": sp["end_date"],
                            "label": f"{sp['sprint_name']} ({sp['start_date']} to {sp['end_date']})",
                            "count": len(sp_rows),
                            "rows": sp_rows[:MAX_SOURCE_ROWS],
                        }
                    )

            # Upcoming sprints starting in Next week
            upcoming_sprints = fetch_all(
                conn,
                "SELECT DISTINCT sprint_name, start_date, end_date FROM sprint "
                "WHERE start_date BETWEEN ? AND ? ORDER BY start_date",
                (ws, we),
            )
            flow_next_msg = (
                f"{upcoming_sprints[0]['sprint_name']} starts {upcoming_sprints[0]['start_date']}. No flow data yet."
                if edition == "Next" and upcoming_sprints
                else ("No flow data yet." if edition == "Next" else "")
            )

            numbers = [
                _make_number(
                    "prs_merged", "PRs merged", len(merged_prs), "PRs", pr_state, pr_msg,
                    "team", "pull_request", "COUNT(*) where is_merged = 1",
                    f"team={team_name}, merged_at in {ws}..{we}", latest["pull_request"], merged_prs,
                ),
                _make_number(
                    "prs_opened", "PRs opened", len(opened_prs), "PRs", pr_state, pr_msg,
                    "team", "pull_request", "COUNT(*) by created_at",
                    f"team={team_name}, created_at in {ws}..{we}", latest["pull_request"], opened_prs,
                ),
                _make_number(
                    "prs_open", "PRs open / pending", len(open_prs), "PRs",
                    "no_data" if (not team_has_pr_data or edition == "Past") else "ok",
                    "No pull request data for this team" if not team_has_pr_data else ("Not tracked historically" if edition == "Past" else ""),
                    "team", "pull_request", "COUNT(*) where state = 'open'",
                    f"team={team_name}, state='open'", latest["pull_request"], [] if edition == "Past" else open_prs,
                ),
                _make_number(
                    "median_cycle_time_hrs", "Median cycle time", med_ct, "h", ct_state, ct_msg,
                    "team", "pull_request", "MEDIAN(cycle_time_hrs) on merged PRs (NULL excluded)",
                    f"team={team_name}, is_merged=1, merged_at in {ws}..{we}", latest["pull_request"], merged_prs,
                ),
                _make_number(
                    "large_prs", "Large PRs merged", len(large_prs), "PRs", pr_state, pr_msg,
                    "team", "pull_request", "COUNT(*) where flag_large_pr = 1",
                    f"team={team_name}, is_merged=1, merged_at in {ws}..{we}", latest["pull_request"], large_prs,
                ),
                _make_number(
                    "self_merged", "Self-merged PRs", len(self_prs), "PRs", pr_state, pr_msg,
                    "team", "pull_request", "COUNT(*) where flag_self_merged = 1",
                    f"team={team_name}, is_merged=1, merged_at in {ws}..{we}", latest["pull_request"], self_prs,
                ),
                _make_number(
                    "merged_no_approval", "Merged without approval", len(no_appr_prs), "PRs", pr_state, pr_msg,
                    "team", "pull_request", "COUNT(*) where flag_merged_no_approval = 1",
                    f"team={team_name}, is_merged=1, merged_at in {ws}..{we}", latest["pull_request"], no_appr_prs,
                ),
                _make_number(
                    "commits_activity", "Commits (merged PR activity)", len(commits_rows), "commits", cm_state, cm_msg,
                    "team", "merged_pr_activity", "COUNT(*) joined via team_repo",
                    f"repos={team_repos}, day_date in {ws}..{we}", latest["merged_pr_activity"], commits_rows,
                ),
                _make_number(
                    "copilot_interactions", "Copilot interactions", cp_inter, "interactions", cp_state, cp_msg,
                    "organization", "copilot_model_day", "SUM(interactions) — org level, not per team",
                    f"day_date in {ws}..{we}", latest["copilot_model_day"], copilot_rows,
                ),
                _make_number(
                    "copilot_generations", "Copilot code generations", cp_gen, "generations", cp_state, cp_msg,
                    "organization", "copilot_model_day", "SUM(code_generations) — org level, not per team",
                    f"day_date in {ws}..{we}", latest["copilot_model_day"], copilot_rows,
                ),
                _make_number(
                    "copilot_gross_usd", "Copilot gross cost", gross_usd, "USD", co_state, co_msg,
                    "organization", "v_cost_daily", "SUM(gross_usd) from v_cost_daily (breakdown='date')",
                    f"day_date in {ws}..{we}", latest["v_cost_daily"], cost_rows,
                ),
            ]

            attention = evaluate_pr_attention(
                merged_prs=merged_prs,
                open_prs=open_prs if edition in ("Current", "Next") else [],
                as_of_date=as_of_date,
            )

            # Template-only headlines (no LLM)
            if edition == "Past":
                if pr_state == "ok" and med_ct is not None:
                    headline = f"{team_name} merged {len(merged_prs)} pull requests last week with a median cycle time of {med_ct} h"
                elif pr_state == "ok":
                    headline = f"{team_name} merged {len(merged_prs)} pull requests last week"
                else:
                    headline = f"{team_name} — {pr_msg}"
                subheads = [
                    f"{len(commits_rows)} commits (merged PR activity)" if cm_state == "ok" else cm_msg,
                    f"Org Copilot gross cost: ${gross_usd:,.2f}" if co_state == "ok" else co_msg,
                ]
            elif edition == "Current":
                if pr_state == "ok":
                    headline = f"{team_name}: {len(merged_prs)} PRs merged so far, {len(open_prs)} still open"
                else:
                    headline = f"{team_name} — {pr_msg}"
                subheads = [
                    f"Data available through {latest['pull_request']}",
                    f"{len(attention)} item(s) flagged for attention",
                ]
            else:
                headline = f"{team_name}: {len(open_prs)} open PRs rolling into next week"
                subheads = [
                    f"Actuals: {pr_msg}" if pr_state != "ok" else f"{len(merged_prs)} PRs merged",
                    (
                        f"Upcoming: {upcoming_sprints[0]['sprint_name']} ({upcoming_sprints[0]['start_date']} to {upcoming_sprints[0]['end_date']})"
                        if upcoming_sprints
                        else "No sprint starts in this window"
                    ),
                ]

            editions[edition] = {
                "range": w,
                "status": "ok" if pr_state == "ok" else pr_state,
                "headline": headline,
                "subheads": subheads,
                "numbers": numbers,
                "attention": attention,
                "sections": {
                    "prs": {
                        "state": pr_state,
                        "message": pr_msg,
                        "merged": merged_prs[:MAX_SOURCE_ROWS],
                        "open": open_prs[:MAX_SOURCE_ROWS],
                        "cycle_time_chart": [
                            {
                                "short_label": f"#{p['pr_number']}",
                                "label": f"{p['repo']}#{p['pr_number']}",
                                "title": p["title"],
                                "cycle_time_hrs": p["cycle_time_hrs"],
                            }
                            for p in merged_prs
                            if p.get("cycle_time_hrs") is not None
                        ],
                    },
                    "commits": {
                        "state": cm_state,
                        "message": cm_msg,
                        "repos": team_repos,
                        "count": len(commits_rows),
                        "rows": commits_rows[:MAX_SOURCE_ROWS],
                    },
                    "flow": {
                        "scope_note": "Sprint-level, not weekly",
                        "message": flow_next_msg,
                        "sprints": flow_sprints,
                        "count": len(flow_rows),
                        "rows": flow_rows[:MAX_SOURCE_ROWS],
                    },
                    "copilot": {
                        "scope_note": "Organization level, not per team",
                        "usage_state": cp_state,
                        "usage_message": cp_msg,
                        "cost_state": co_state,
                        "cost_message": co_msg,
                        "daily_cost_chart": [
                            {"day_date": r["day_date"], "gross_usd": round(r["gross_usd"] or 0.0, 2)}
                            for r in cost_rows
                        ],
                    },
                    "upcoming_sprints": upcoming_sprints,
                },
            }

        return {
            "as_of": as_of_date,
            "week_start": week_start,
            "team": team_name,
            "team_repos": team_repos,
            "freshness": freshness,
            "data_quality": dq["summary"],
            "data_quality_total": dq["total"],
            "editions": editions,
        }


def get_source_rows(number_id: str, edition: str, team: str | None = None, as_of: str | None = None) -> dict[str, Any]:
    with get_conn() as conn:
        cfg = get_settings(conn)
        week_start = cfg.get("week_start", "monday")
        as_of_date = as_of or cfg.get("as_of_date", "2026-12-23")
        parse_iso_date(as_of_date)
        windows = week_windows(as_of_date, week_start)
        if edition not in windows:
            raise ValueError("edition must be Past, Current, or Next")
        ws, we = windows[edition]["start"], windows[edition]["end"]
        team_name = (team or DEFAULT_DEVOPS_TEAM).strip()

        if number_id in ("prs_merged", "median_cycle_time_hrs"):
            rows = fetch_all(conn, "SELECT * FROM pull_request WHERE lower(team_name)=lower(?) AND is_merged=1 AND date(merged_at) BETWEEN ? AND ? ORDER BY merged_at LIMIT ?", (team_name, ws, we, MAX_SOURCE_ROWS))
        elif number_id == "prs_opened":
            rows = fetch_all(conn, "SELECT * FROM pull_request WHERE lower(team_name)=lower(?) AND date(created_at) BETWEEN ? AND ? ORDER BY created_at LIMIT ?", (team_name, ws, we, MAX_SOURCE_ROWS))
        elif number_id == "prs_open":
            rows = fetch_all(conn, "SELECT * FROM pull_request WHERE lower(team_name)=lower(?) AND state='open' ORDER BY created_at LIMIT ?", (team_name, MAX_SOURCE_ROWS))
        elif number_id == "large_prs":
            rows = fetch_all(conn, "SELECT * FROM pull_request WHERE lower(team_name)=lower(?) AND is_merged=1 AND flag_large_pr=1 AND date(merged_at) BETWEEN ? AND ? LIMIT ?", (team_name, ws, we, MAX_SOURCE_ROWS))
        elif number_id == "self_merged":
            rows = fetch_all(conn, "SELECT * FROM pull_request WHERE lower(team_name)=lower(?) AND is_merged=1 AND flag_self_merged=1 AND date(merged_at) BETWEEN ? AND ? LIMIT ?", (team_name, ws, we, MAX_SOURCE_ROWS))
        elif number_id == "merged_no_approval":
            rows = fetch_all(conn, "SELECT * FROM pull_request WHERE lower(team_name)=lower(?) AND is_merged=1 AND flag_merged_no_approval=1 AND date(merged_at) BETWEEN ? AND ? LIMIT ?", (team_name, ws, we, MAX_SOURCE_ROWS))
        elif number_id == "commits_activity":
            repos = [r["repo"] for r in fetch_all(conn, "SELECT repo FROM team_repo WHERE lower(team_name)=lower(?)", (team_name,))]
            if not repos:
                rows = []
            else:
                ph = ",".join(["?"] * len(repos))
                rows = fetch_all(conn, f"SELECT * FROM merged_pr_activity WHERE repo IN ({ph}) AND day_date BETWEEN ? AND ? LIMIT ?", tuple(repos) + (ws, we, MAX_SOURCE_ROWS))
        elif number_id in ("copilot_interactions", "copilot_generations"):
            rows = fetch_all(conn, "SELECT * FROM copilot_model_day WHERE day_date BETWEEN ? AND ? LIMIT ?", (ws, we, MAX_SOURCE_ROWS))
        elif number_id == "copilot_gross_usd":
            rows = fetch_all(conn, "SELECT * FROM v_cost_daily WHERE day_date BETWEEN ? AND ? LIMIT ?", (ws, we, MAX_SOURCE_ROWS))
        else:
            raise ValueError(f"Unknown number_id: {number_id}")

        return {"number_id": number_id, "edition": edition, "team": team_name, "range": windows[edition], "rows": rows}
