# Backend Run Guide — DevOps Newspaper

## Start Backend
From the repo root (Windows PowerShell):
```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --reload --port 8000
```

## Endpoints
- `GET /api/health`
- `GET /api/meta`
- `GET /api/newspaper/devops?team=QuickLedger&as_of=2026-12-23`
- `GET /api/source/devops?number_id=prs_merged&edition=Past&team=QuickLedger`
- `GET /api/data-quality`

## Tests
```powershell
.\.venv\Scripts\pytest.exe backend/tests
```

## Notes
- The SQLite database `cleaned_data/newspaper.db` is opened strictly **read-only** (`mode=ro`).
- Only whitelisted tables/views in `backend/config.py` may be queried. `copilot_cost` is forbidden; only `v_cost_daily` is used.
- PR timestamps are in **UTC** (ISO-8601 strings ending in `Z`).
