# `farm_twin.api`

FastAPI REST boundary (`routers.py`, `runtime.py`), PostgreSQL-backed `SQLApplicationService` (`service.py`), and leased async job queue (`jobs.py`, `worker.py`).

## Public Entry Points
- `create_app(service)` -> FastAPI app (`/api/v1/...`)
- `SQLApplicationService(session_factory, authenticate_token=...)`
- `PostgresJobQueue(session)`

## Running Locally
```powershell
docker compose up -d postgis
.\.venv311\Scripts\python.exe -m alembic upgrade head
.\.venv311\Scripts\python.exe -m uvicorn farm_twin.api.runtime:app --reload
```

## Running Tests
```powershell
.\.venv311\Scripts\python.exe -m pytest -p no:langsmith tests/test_api.py -v
```
