# Farm Twin research extension — engineering report

## Executive summary

The local main working tree now contains bounded, CPU-executable research prototypes for FT01–FT04, integrated with the existing application job queue. The synthetic benchmarks run and the application starts. The requested complete research platform is **partially implemented**. Independent field evidence, full controllers, production research data workflows and comprehensive dashboards remain outstanding. No paper is publication-ready.

## Repository and integration

The existing system uses Python scientific services, AquaCrop reference simulation, FastTwin, PostgreSQL/PostGIS persistence, FastAPI, a worker queue and a React frontend. The existing crop, financial and provider services remain in place. The native AquaCrop divergence remains an existing experimental limitation. HALO internals and the technical guide books were left untouched.

The new `farm_twin/research/` package contains evidence contracts, local append-only SQLite storage, as-of snapshots and replay, ingestion, statistical utilities, scientific kernels and experiment runners. The existing database queue executes bounded synthetic studies through `POST /api/v1/research/runs`. `GET /api/v1/research/runs/{job_id}` returns job status and results. The existing frontend includes a bilingual research-only selector, polling and JSON export. The research vault is local SQLite, not a new PostGIS schema. There are no database migrations.

Modified files include `.gitignore`, `farm_twin/api/routers.py`, `farm_twin/api/service.py`, `farm_twin/runtime_services.py`, `frontend/src/App.tsx`, `frontend/src/api/client.ts`, `tests/test_api.py` and `tests/TEST_INDEX.md`. New files include `farm_twin/research/`, `frontend/src/components/ResearchPanel.tsx`, five `tests/test_research_*.py` files and `docs/research/` documentation. No staging, commits, branch changes or pushes were made.

## Scientific implementation

FT01 uses discrete hazards with censored onset likelihood, consecutive heat exposure, Bayesian decision loss and finite information trees. The assumed response model is synthetic. FT02 conserves water in bounded channel accounting and compares a stochastic toy schedule with a continuous plan across all six-slot interruption paths. FT03 uses integer paise, all-or-none commitments and a bounded two-stage recourse oracle. FT04 implements exact local RY/CNOT statevector sampling, small classical distribution models and budgeted search. Detailed assumptions and results are in the four study notes.

The heat risk is exposure, not causal damage. Pump rewards are unitless. The FPO oracle assumes fixed net prices and recoverable advances. The quantum simulator uses a simplified uniform-mixture noise model. None of these assumptions is field-validated.

## Dependencies and installation

No new packages were installed. The existing Python 3.11 environment supplies NumPy, SciPy, Pydantic, SQLAlchemy, pytest, Hypothesis and the optional Excel reader. The frontend uses its existing lockfile. From the repository root use the existing `.venv311` environment and run the commands in `docs/research/reproducibility.md`. Start the stack with `.\scripts\run_all.ps1`.

## Verification and performance

The existing Python suite initially passed 258 tests, with 17 skipped and 3 expected failures. The first expanded suite had two integration failures, which were fixed. A real PostGIS queue round trip was added and exposed an idempotency conflict on status reads, which was fixed. Final verification results are recorded below.

The final full suite passed 276 tests, with 17 skipped and 3 expected failures, in 174.25 seconds. The focused real PostGIS job round trip and test-index checks passed. Research-package mypy and Ruff passed. Frontend production build passed and 46 frontend tests passed. The research-only coverage run measured 79% combined statement and branch coverage, below the requested 85% target. Earlier runs encountered orphaned workers with an outdated handler list. Those stale project workers were stopped before the final successful run.

`scripts/run_all.ps1` started the local stack. `/health` returned `ok`, `/ready` returned `ready`, and the frontend returned HTTP 200. The PostGIS container was running. The stack was left running.

The benchmark seed was 20261214. On the local Intel i7-1255U system, instrumented runtimes were approximately 1.88 seconds for FT01, 19.65 seconds for FT02, 0.36 seconds for FT03 and 17.25 seconds for FT04. These include tracing overhead and are not production latency measurements. Peak Python-traced allocations were 13.1 MiB, 0.92 MiB, 1.8 KiB and 0.93 MiB respectively. Total process memory was not measured.

## Study decisions

| Study | Decision | Strongest available baseline | Evidence gap |
|---|---|---|---|
| FT01 | HOLD | Never ask, always ask and perfect information | Independent stage and farmer response histories, calibrated forecasts and transfer |
| FT02 | HOLD | Exact small oracle and continuous planning | Feeder records, measured losses and a coupled field controller |
| FT03 | HOLD | Exact bounded recourse oracle | Consented transactions, deadlines, grade and withdrawal observations |
| FT04 | KILL advantage claim on this benchmark | Enumeration and uniform without replacement | Independent harder tasks, equal tuning budgets, repeated seeds and ablations |

The companion benchmark numbers are reproduced in the study notes. The synthetic heat gain interval spans zero. The pump policy loses under low actual interruption rates. The INR 600 example yields 120 kg. The five-bit stress space is small enough to enumerate.

## Remaining work

The full requested system still needs production PostGIS research imports, snapshots and consent lifecycle; independently isolated outcome access; resumable and cancellable jobs; richer provider caching and historical archives; crop-specific stage calibration and compound hazards; full stochastic irrigation and FPO optimization with CVaR and deadlines; comprehensive comparison and transfer protocols; resource-matched quantum ablations; and dedicated accessible dashboards for each workflow. Hardware execution was not attempted. No field data or paid services were purchased.

Full-package mypy already had errors at baseline. Research-package mypy passes. The research coverage target remains unmet. No validation claim is made for guava yield, farmer behavior, field water savings or quantum advantage. The next executable task is described in `progress.md`.
