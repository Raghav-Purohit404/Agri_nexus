# Reproduce the CPU studies

Use the existing Python 3.11 environment from the repository root. The core dependencies already include NumPy, SciPy and Pydantic. The frontend uses its existing package lock. No new runtime dependency was introduced.

```powershell
.\.venv311\Scripts\python.exe -m farm_twin.research.experiments.run --study FT01 --mode smoke --seed 20261214
.\.venv311\Scripts\python.exe -m farm_twin.research.experiments.run --study FT02 --mode benchmark
.\.venv311\Scripts\python.exe -m farm_twin.research.experiments.run --study FT03 --mode smoke
.\.venv311\Scripts\python.exe -m farm_twin.research.experiments.run --study FT04 --mode benchmark
.\.venv311\Scripts\python.exe -m pytest -q tests/test_research_temporal.py tests/test_research_science.py tests/test_research_extended.py
.\.venv311\Scripts\python.exe -m ruff check farm_twin/research
.\.venv311\Scripts\python.exe -m mypy farm_twin/research --follow-imports=silent
pnpm --dir frontend build
```

Each run creates a unique directory under `artifacts/research/` containing results and a manifest. `--output` can point to a temporary directory. `farm_twin.research.reporting.export_frontier` exports a CSV and SVG for heat or pump results. The manifest records Git HEAD, tracked diff hash, a working-tree hash incorporating untracked files, Python and package versions, elapsed time and peak Python allocation. Preserve the reviewed source tree alongside a run until it is committed by its owner. Memory is Python-traced allocation, not total process RSS. Full evaluation is deliberately rejected until independent data and a locked protocol exist.

The application uses the existing `scripts/run_all.ps1` stack and worker configuration. A running worker must use `farm_twin.runtime_services:create_worker` through `FARM_TWIN_WORKER_FACTORY`. Submit research runs with the authenticated research panel or the API and an `Idempotency-Key` header. Results are research-only.
