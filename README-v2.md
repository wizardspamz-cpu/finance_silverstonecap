# Mutual Fund Decision Engine

This is the clean v2 foundation for the mutual fund software website.

## Structure

- `backend/` - FastAPI backend and data ingestion services.
- `frontend/` - Next.js frontend scaffold.
- `database/schema.sql` - SQLite schema for funds, NAV, metrics, holdings, and scores.
- `data/imports/` - Raw files manually added or uploaded.
- `data/processed/` - Local SQLite database and processed outputs.
- `docs/v2/` - Product blueprint, data dictionary, and scoring methodology.

## Backend Setup

```powershell
python -m pip install -r backend\requirements.txt
python -m backend.app.db.bootstrap
python -m uvicorn backend.app.main:app --reload
```

Backend URL:

```text
http://127.0.0.1:8000
```

Health endpoint:

```text
http://127.0.0.1:8000/api/health
```

## Frontend Setup

```powershell
cd frontend
npm install
npm run dev
```

Frontend URL:

```text
http://localhost:3000
```

## First Data Import

Use the backend upload endpoint:

```text
POST /api/admin/import/amfi-nav-file
```

Upload an AMFI `NAVAll.txt` file. The backend stores fund identity and NAV history in the local SQLite database.
