# Run the local demo now

The demo stack is running locally against the real PostGIS container. Last verified 2026-12-13 23:52 +05:30: `/health` returned `ok`; `/ready` returned `ready`, database `ok`, migration `0006_privacy_tombstones`, and engine `aquacrop_ospy`; frontend returned HTTP 200. The Playwright desktop/mobile matrix passed 25 cases with 1 expected desktop-only skip.

## URLs

- Frontend: http://127.0.0.1:5173
- API health: http://127.0.0.1:8000/health
- API readiness: http://127.0.0.1:8000/ready
- OpenAPI: http://127.0.0.1:8000/api/v1/openapi.json

Sign in with one of the demo roles: `farmer`, `adviser`, `viewer`, or `admin`. Generated local passwords are stored in the git-ignored `.env.local-credentials`; this document does not contain passwords.

## Start and stop

To start or restart the stack from the repository root, run `scripts\run_all.ps1`. It checks Docker, starts PostGIS, waits for health, migrates, seeds idempotently, then starts the API, worker, and Vite frontend. It opens the frontend when ready.

To stop API, worker, and frontend while leaving PostGIS up, run `scripts\stop_all.ps1`. Add `-StopDatabase` only when the database container should stop too. Logs are in `logs\api.log`, `logs\worker.log`, and `logs\frontend.log`.

## Demo data and limits

`DEMO DATA` is illustrative. The three plot areas are nominal conversions of 800, 600, and 1,300 sq ft; their contiguous polygons are generated illustrative geometry and are not surveyed boundaries. Provenance is ESTIMATED. Do not treat these records as a farm survey or measured field observations.

The API uses the AquaCrop-OSPy reference engine, labelled **fixture matched; not field-validated**. The native implementation remains experimental and requires explicit selection with a must-show warning. No crop-yield prediction is shown in the planner. Provider status is explicit; unavailable providers show `NOT CONFIGURED`. Optimization remains `NOT CONFIGURED` in the UI without measured payoff and capex inputs.

The API has working PostGIS-backed season and optimization queue handlers for explicitly supplied caller inputs, Coach Today, Fake LLM SSE chat/checkpoints, and recommendation approval. These demo paths do not establish scientific validation or live LLM behavior.

## Measured checks

On 2026-11-30, `/health`, `/ready`, properties, plot detail, simulation job, optimization job, Coach Today, agent SSE, and recommendation approval were exercised with `Invoke-RestMethod`/`Invoke-WebRequest` against this stack. Both jobs returned `SUCCEEDED`; the seeded property returned 3 plots. Playwright against the same stack: 13 passed, 1 skipped (mobile drawing unsupported by the current SVG canvas); serious/critical axe checks passed on desktop and mobile. Screenshots are in `docs\screenshots\`.

## Update: categorized document workflow (2026-12-01)

The running API serves Alembic head `0006_privacy_tombstones`; `/health` is `ok`, `/ready` is `ready`, and document batch/list/review routes are available. In Farm setup, upload supported files and set category, farm, optional plot, source, and observation period. Category parsers provide review candidates; imported and OCR-derived values remain uncommitted until human confirmation, and OCR confidence requires review.

## Latest whole-project checks (2026-12-13)

- Python: 258 passed, 17 skipped, 3 xfailed; coverage 70% (9,896 statements, 2,929 missed), below the 75% target.
- Frontend: 46 unit tests passed, production build passed, Playwright 25 passed and 1 expected desktop-only skip; serious/critical axe findings 0.
- Ruff, pip consistency, Docker Compose syntax, heuristic secrets scan and in-process license audit passed. Full mypy after the newest modules, hosted CI and pip-audit have no current result; see `FINAL_REPORT.md`.

The real PostGIS API/schema suite measured 8 passed; frontend unit tests measured 40 passed and build passed; live mobile Farm setup/document listing measured 1 passed. Full Playwright previously had 14 passes, one expected desktop-only skip, and one API 429 failure at the final mobile axe setup. Current API logs after its code refresh are in `logs/api-20261201.log` and `logs/api-20261201.err.log`; prior `logs/api.log` is retained.
