# Week Windows, Missing-Data Rules, and Attention Rules

## Week Boundaries
- Default `as_of_date` and `week_start` come from the `settings` table (`2026-12-23`, `monday`).
- **Current Week**: Monday–Sunday containing `as_of_date` (`2026-12-21` to `2026-12-27`).
- **Past Week**: the 7-day window immediately before Current (`2026-12-14` to `2026-12-20`).
- **Next Week**: the 7-day window immediately after Current (`2026-12-28` to `2027-01-03`).
- All PR timestamps are **UTC** (`Z`).

## Missing-Data Rule (Stale First)
1. If a source's `latest_date < week_start` → `state = "stale"`, message: `"Data not updated since <latest_date>"`.
2. Else if the selected window has 0 rows → `state = "no_data"`, message: `"No data for this period"`.
3. Never return `0` when `state != "ok"` (always return `value = null`).

## Attention Rules (R1–R5)
- **R1**: Large PR merged (`flag_large_pr = 1`)
- **R2**: Self-merged PR (`flag_self_merged = 1`)
- **R3**: Merged without approval (`flag_merged_no_approval = 1`)
- **R4**: PR open longer than **48 h** at `as_of`
- **R5**: Merged PR with `cycle_time_hrs` above **72 h**
