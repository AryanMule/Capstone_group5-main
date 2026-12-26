"""Attention rules (R1-R5) for the DevOps Newspaper with named-constant thresholds."""

from __future__ import annotations

import datetime as dt
from typing import Any

PR_OPEN_TOO_LONG_HRS = 48.0
PR_CYCLE_TIME_HIGH_HRS = 72.0

RULES_META = {
    "R1": "Large PR merged (flag_large_pr = 1)",
    "R2": "Self-merged PR (flag_self_merged = 1)",
    "R3": "Merged without approval (flag_merged_no_approval = 1)",
    "R4": f"PR open longer than {int(PR_OPEN_TOO_LONG_HRS)} h at as-of",
    "R5": f"Merged PR with cycle time above {int(PR_CYCLE_TIME_HIGH_HRS)} h",
}


def _parse_utc_ts(ts: str | None) -> dt.datetime | None:
    if not ts:
        return None
    s = ts.strip().replace("Z", "+00:00")
    try:
        parsed = dt.datetime.fromisoformat(s)
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=dt.timezone.utc)
        return parsed
    except ValueError:
        return None


def _row_ref(row: dict[str, Any]) -> dict[str, Any]:
    return {
        "source_file": row.get("source_file"),
        "source_sheet": row.get("source_sheet"),
        "source_row": row.get("source_row"),
    }


def evaluate_pr_attention(
    merged_prs: list[dict[str, Any]],
    open_prs: list[dict[str, Any]],
    as_of_date: str,
) -> list[dict[str, Any]]:
    """Evaluate R1-R5 on merged and open PRs for one edition."""
    items: list[dict[str, Any]] = []
    as_of_end = dt.datetime.fromisoformat(as_of_date).replace(
        hour=23, minute=59, second=59, tzinfo=dt.timezone.utc
    )

    for pr in merged_prs:
        label = f"{pr['repo']}#{pr['pr_number']}"
        base_item = {
            "ref": label,
            "repo": pr["repo"],
            "pr_number": pr["pr_number"],
            "title": pr["title"],
            "author": pr.get("author"),
            "cycle_time_hrs": pr.get("cycle_time_hrs"),
            "changed_lines": pr.get("changed_lines"),
        }
        src = {"view_or_table": "pull_request", "row_ref": _row_ref(pr)}

        if pr.get("flag_large_pr") == 1:
            items.append({"rule_id": "R1", "rule_text": RULES_META["R1"], "item": base_item, "source": src})
        if pr.get("flag_self_merged") == 1:
            items.append({"rule_id": "R2", "rule_text": RULES_META["R2"], "item": base_item, "source": src})
        if pr.get("flag_merged_no_approval") == 1:
            items.append({"rule_id": "R3", "rule_text": RULES_META["R3"], "item": base_item, "source": src})
        ct = pr.get("cycle_time_hrs")
        if ct is not None and ct > PR_CYCLE_TIME_HIGH_HRS:
            items.append({"rule_id": "R5", "rule_text": RULES_META["R5"], "item": base_item, "source": src})

    for pr in open_prs:
        created = _parse_utc_ts(pr.get("created_at"))
        if created is None:
            continue
        age_hrs = (as_of_end - created).total_seconds() / 3600.0
        if age_hrs > PR_OPEN_TOO_LONG_HRS:
            label = f"{pr['repo']}#{pr['pr_number']}"
            items.append(
                {
                    "rule_id": "R4",
                    "rule_text": RULES_META["R4"],
                    "item": {
                        "ref": label,
                        "repo": pr["repo"],
                        "pr_number": pr["pr_number"],
                        "title": pr["title"],
                        "author": pr.get("author"),
                        "age_hrs": round(age_hrs, 1),
                    },
                    "source": {"view_or_table": "pull_request", "row_ref": _row_ref(pr)},
                }
            )

    return items
