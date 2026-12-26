"""Central configuration constants for the DevOps Newspaper backend."""

from __future__ import annotations

from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
DB_PATH = ROOT_DIR / "cleaned_data" / "newspaper.db"
DB_URI = f"file:{DB_PATH.as_posix()}?mode=ro"

DEFAULT_DEVOPS_TEAM = "QuickLedger"
CORS_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

MAX_ROW_REFS = 100
MAX_SOURCE_ROWS = 200

# Hard-coded whitelist of allowed tables and views (never accepted from user input).
# Notably, `copilot_cost` is EXCLUDED — only `v_cost_daily` is permitted.
ALLOWED_SOURCES = frozenset(
    {
        "pull_request",
        "pr_reviewer",
        "merged_pr_activity",
        "team_repo",
        "copilot_model_day",
        "flow",
        "sprint",
        "load_issue",
        "settings",
        "source_freshness",
        "v_cost_daily",
        "v_source_freshness",
        "v_week_window",
        "v_devops_prs",
        "v_devops_pr_times",
        "v_devops_commits_by_sprint",
        "v_devops_flow_time",
        "v_devops_copilot_usage",
        "v_devops_copilot_cost",
    }
)
