# Innovative Newspaper by Role

**Status:** DevOps edition built; other roles (Scrum Master, Agile Team, Product Manager, CXO) not yet built.

Local, reproducible SQLite database (`cleaned_data/newspaper.db`), read-only FastAPI backend (`backend/`), and React + Vite frontend (`frontend/`) for the **DevOps Edition** newspaper.

## Repository Structure
- `cleaned_data/` — Cleaned source files (`Project_data_cleaned.xlsx` + 4 JSONs), `build_cleaned_db.py`, `readiness_check.py`, and `newspaper.db`
- `sql/` — `schema.sql` (33 tables) and `views.sql` (31 views)
- `config/` — `settings.yaml` (`as_of_date`, `week_start`) and `roles.yaml`
- `docs/` — [DATABASE_NOTES.md](docs/DATABASE_NOTES.md) and [DEVOPS_CARDS.md](docs/DEVOPS_CARDS.md)
- `backend/` — Read-only FastAPI API and `backend/tests/`
- `frontend/` — Vite + React UI (requires **Node 20+**)

## Coverage Notes
- **QuickLedger**: 61 PRs (`mobile-app`) and 51 mapped commits (**default team for DevOps**).
- **MosaicHub**: 38 PRs (`admin-console`) and **no commits** recorded.
- For all known data limitations, conflicts, and cost-breakdown rules, see [docs/DATABASE_NOTES.md](docs/DATABASE_NOTES.md).

## Run Instructions

### Windows (PowerShell)
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
.\.venv\Scripts\python.exe cleaned_data/build_cleaned_db.py
.\.venv\Scripts\python.exe cleaned_data/readiness_check.py
.\.venv\Scripts\python.exe -m pytest backend/tests -v

# Terminal 1: Backend
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --reload --port 8000

# Terminal 2: Frontend (Node 20+)
cd frontend
npm install
npm run dev
```

### Linux / macOS
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python cleaned_data/build_cleaned_db.py
python cleaned_data/readiness_check.py
python -m pytest backend/tests -v

# Terminal 1: Backend
python -m uvicorn backend.main:app --reload --port 8000

# Terminal 2: Frontend (Node 20+)
cd frontend && npm install && npm run dev
```

Open: `http://localhost:5173`
