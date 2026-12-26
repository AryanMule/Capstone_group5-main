# DevOps Edition — Cards, Charts & Tables Reference

Every formula below is verified directly against `backend/newspaper.py` and `cleaned_data/newspaper.db` (read-only).

## Key Number Cards (11 per edition)

| Card ID | Label | Source Table / View | Formula | Date Grain | Filters | Supporting IDs | Missing-Data Behavior |
|---|---|---|---|---|---|---|---|
| `prs_merged` | PRs merged | `pull_request` | `COUNT(*)` | daily (`merged_at`) | `lower(team_name)=lower(team)`, `is_merged=1`, `date(merged_at) BETWEEN ws AND we` | `source_file/sheet/row` | `value: null`, `state: stale` if `latest < ws`, else `no_data` |
| `prs_opened` | PRs opened | `pull_request` | `COUNT(*)` | daily (`created_at`) | `lower(team_name)=lower(team)`, `date(created_at) BETWEEN ws AND we` | `source_file/sheet/row` | Same as above |
| `prs_open` | PRs open / pending | `pull_request` | `COUNT(*)` | snapshot at `as_of` | `lower(team_name)=lower(team)`, `state='open'` | `source_file/sheet/row` | **Past**: `no_data` (`"Not tracked historically"`); other teams without PRs: `no_data` |
| `median_cycle_time_hrs` | Median cycle time | `pull_request` | `MEDIAN(cycle_time_hrs)` (NULL excluded) | daily (`merged_at`) | `is_merged=1`, `date(merged_at) BETWEEN ws AND we` | `source_file/sheet/row` | `value: null` if stale or no merged PRs |
| `large_prs` | Large PRs merged | `pull_request` | `COUNT(*)` | daily (`merged_at`) | `is_merged=1`, `flag_large_pr=1`, `date(merged_at) BETWEEN ws AND we` | `source_file/sheet/row` | `value: null` if stale/no_data |
| `self_merged` | Self-merged PRs | `pull_request` | `COUNT(*)` | daily (`merged_at`) | `is_merged=1`, `flag_self_merged=1`, `date(merged_at) BETWEEN ws AND we` | `source_file/sheet/row` | `value: null` if stale/no_data |
| `merged_no_approval` | Merged without approval | `pull_request` | `COUNT(*)` | daily (`merged_at`) | `is_merged=1`, `flag_merged_no_approval=1`, `date(merged_at) BETWEEN ws AND we` | `source_file/sheet/row` | `value: null` if stale/no_data |
| `commits_activity` | Commits (merged PR activity) | `merged_pr_activity` + `team_repo` | `COUNT(*)` | daily (`day_date`) | `repo IN (team_repos)`, `day_date BETWEEN ws AND we` | `source_file/sheet/row` | `stale` if `MAX(day_date) < ws`; `no_data` (`"No commits recorded for this team"`) if empty |
| `copilot_interactions` | Copilot interactions | `copilot_model_day` | `SUM(interactions)` | daily (`day_date`) | `day_date BETWEEN ws AND we` (org level) | `source_file/sheet/row` | `stale` / `no_data` with `value: null` |
| `copilot_generations` | Copilot code generations | `copilot_model_day` | `SUM(code_generations)` | daily (`day_date`) | `day_date BETWEEN ws AND we` (org level) | `source_file/sheet/row` | `stale` / `no_data` with `value: null` |
| `copilot_gross_usd` | Copilot gross cost | `v_cost_daily` (`breakdown='date'`) | `SUM(gross_usd)` | daily (`day_date`) | `day_date BETWEEN ws AND we` (org level) | `source_file/sheet/row` | `stale` / `no_data` with `value: null` |

## Charts & Tables

| Component | Source | Grain | Notes |
|---|---|---|---|
| PR Cycle Time Bar Chart | `pull_request` | per merged PR | Excludes unmerged PRs (`NULL` `cycle_time_hrs`); x-axis shows every `#pr_number`; tooltip shows `repo#number — title — hours`. |
| Merged PRs Table | `pull_request` + `pr_reviewer` (`is_bot = 0`) | per merged PR | Shows flags (`Large`, `Self-merged`, `No approval`); hidden when PR data is `stale`. |
| Commits Table | `merged_pr_activity` + `team_repo` | daily | Empty state for MosaicHub (`"No commits recorded for this team"`). |
| Delivery Flow Tables | `flow` + `sprint` | sprint-level | Separate table per overlapping sprint (`Sprint X (start to end)`). Next edition shows upcoming sprint message with no rows. |
| Copilot Daily Cost Line Chart | `v_cost_daily` | daily | Single breakdown (`'date'`), organization level only. |
| Needs Attention Panel | `pull_request` (rules `R1`–`R5`) | per edition | Hidden behind stale message when PR data is `stale`. |
