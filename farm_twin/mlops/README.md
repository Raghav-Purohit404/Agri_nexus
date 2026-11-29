# MLOps foundations

This package contains content-addressed dataset manifests, prediction-time
feature filtering, gate-controlled model lifecycle, feedback attribution,
season-blocked conformal intervals, and thin service pipelines for T13/T2/T5.

## Status and limits

Dataset manifests are written immutably beside the data by default. The feature
store, model registry, learning ledger, consent ledger, and offline queue accept
an injected SQLAlchemy session and use the versioned PostGIS repositories in
`farm_twin.db.mlops_repositories`; their no-session adapters remain for isolated
unit tests. Production wiring must supply a session from `FARM_TWIN_DB__URL`.
Restart-proof behavior is tested against the live PostGIS container. T2/T5 require
injected tested model services. T13 records the emulator version and input hash
and requires a full-simulator fallback outside its training range. T1 remains a
candidate until its caller supplies the D1 several-hundred-season threshold and
positive skill against the best simpler model; `run_pipeline` does not promote
models.

Missing artifact provenance is represented as null and must be supplied before
an artifact is used for a release decision.

## Run checks

```powershell
.\.venv311\Scripts\python.exe -m pytest tests/test_mlops.py -q
.\.venv311\Scripts\python.exe -m ruff check farm_twin/mlops/ tests/test_mlops.py
```
