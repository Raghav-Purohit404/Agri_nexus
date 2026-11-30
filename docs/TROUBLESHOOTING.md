# Troubleshooting Guide

Common issues, failure modes, root causes, and verified resolutions for the Farm Digital Twin repository.

---

## 1. Docker Desktop & PostGIS (Port 5432)

### Issue: Port 5432 already allocated
- **Symptoms**: `Error response from daemon: Ports are not available: exposing port TCP 0.0.0.0:5432 -> 0.0.0.0:0: listen tcp 0.0.0.0:5432: bind: address already in use`
- **Cause**: A local PostgreSQL service is already running on the host machine.
- **Fix**:
  1. Change host port mapping in `docker-compose.yml`:
     ```yaml
     ports: ["5433:5432"]
     ```
  2. Set `FARM_TWIN_DB__URL` to use port 5433:
     ```powershell
     $env:FARM_TWIN_DB__URL = "postgresql+psycopg://farm_twin:farm_twin_local_dev@localhost:5433/farm_twin"
     ```

### Issue: PostGIS container unhealthy or refused connection
- **Symptoms**: `psycopg.OperationalError: connection failed: Connection refused`
- **Cause**: Docker container is still starting or initializing database cluster.
- **Fix**: Check `docker compose ps` and wait until status is `(healthy)`:
  ```powershell
  docker compose up -d postgis
  docker compose ps
  ```

---

## 2. Python Environment & Windows Application Control

### Issue: Application Control blocks `.exe` inside `.venv311/Scripts/`
- **Symptoms**: `An Application Control policy has blocked this file` when running `pytest.exe`, `ruff.exe`, or `mypy.exe`.
- **Cause**: Windows Application Control policy restricts execution of arbitrary binaries in user download folders.
- **Fix**: Always execute tools as Python modules via the python executable:
  ```powershell
  .\.venv311\Scripts\python.exe -m pytest
  .\.venv311\Scripts\python.exe -m ruff check <paths>
  .\.venv311\Scripts\python.exe -m mypy <paths>
  ```

---

## 3. Alembic & Database Migrations

### Issue: `UndefinedTable: relation "alembic_version" does not exist` during downgrade
- **Symptoms**: Downgrade fails with error that `alembic_version` table is missing.
- **Cause**: `downgrade()` previously ran `DROP SCHEMA public CASCADE`, which destroyed Alembic's version tracking table before Alembic could delete the revision record.
- **Fix**: Downgrade explicitly drops application tables (`DROP TABLE IF EXISTS ... CASCADE`) and views/functions, leaving `alembic_version` intact.

### Issue: Alembic autogenerate detects PostGIS internal tables
- **Symptoms**: `test_orm_schema_divergence` reports `remove_table` on `spatial_ref_sys`, `addrfeat`, `loader_lookuptables`.
- **Cause**: PostGIS creates system and geocoder tables in the database which are not in SQLAlchemy's `Base.metadata`.
- **Fix**: In `tests/test_migrations.py`, use `include_object` filter:
  ```python
  def include_object(obj, name, type_, reflected, compare_to):
      if type_ == "table":
          return name in Base.metadata.tables
      return True
  ```

---

## 4. Solar Position Calculations (Decision D6)

### Issue: Spencer (1971) solar noon calculation discrepancy in Jodhpur
- **Symptoms**: Solar zenith at equinox off by ~0.33° from pvlib ephemeris reference.
- **Cause**: Spencer approximation lacks higher-order astronomical perturbations; Jodhpur (73.0243° E) is 9.48° west of IST meridian (82.5° E), causing true solar noon to occur at ~12:36–12:45 IST rather than 12:00.
- **Fix**: Implemented Kepler-based Michalsky (1988) algorithm matching pvlib `ephemeris()` to $< 0.01^\circ$. Tests scan 1-minute grid for true solar noon and record both true solar noon and hourly sampled values.


## 6. Local demo runtime

### Issue: Browser login succeeds but workspace requests fail
- **Cause**: Browser CORS preflight must be answered before bearer-token middleware.
- **Fix**: Keep `FARM_TWIN_CORS_ORIGINS` aligned with the Vite URL; restart with `scripts\run_all.ps1`. The runtime answers `OPTIONS` without requiring a bearer token.

### Issue: Queue jobs remain queued or fail
- **Cause**: The worker process is separate from the API. On Windows, asyncio's event loop does not support `add_signal_handler`; on older checkouts the worker exited during startup.
- **Fix**: Check `logs\worker.err.log` and restart the stack. The current worker includes the Windows signal fallback; real job errors are available from the authenticated `/api/v1/jobs/{job_id}` response and `logs\worker.log`.

### Issue: Demo records appear realistic
- **Cause**: The seed uses coordinates to construct illustrative, contiguous plot polygons.
- **Fix**: Treat the visible `DEMO DATA` and ESTIMATED provenance labels as mandatory. Replace geometry only with surveyed evidence and its provenance. The engine is labelled `native engine not reference-matched`.
