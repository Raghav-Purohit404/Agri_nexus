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

## Categorized document uploads

`POST /api/v1/uploads/documents` accepts a multipart batch: repeated `files` fields and a `metadata` JSON array with one entry per file (`category`, `property_id`, optional `plot_id`, `source`, `observation_start`, and `observation_end`). Categories cover soil, weather, crop, irrigation, groundwater, GIS, satellite, solar, machinery, market/economic, sensor/IoT, and other records. Supported file declarations are PDF, UTF-8 CSV/text, JSON/GeoJSON, and ZIP, with a 25 MiB aggregate batch limit. `GET /api/v1/properties/{property_id}/documents` lists metadata without returning file bytes.

The upload flow stores each file as `IMPORTED` with `PENDING_PARSER` and `PENDING_REVIEW`; it does not claim that category-specific parsing or validation happened. A batch validates all associations and commits atomically. Identical content for the same owner/farm/plot/category is reported as a duplicate.
