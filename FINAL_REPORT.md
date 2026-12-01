# Farm Digital Twin audit and completion report

**Date:** 2026-12-01 (Asia/Kolkata; follow-up checkpoint appended)
**Overall disposition:** PARTIAL. The audit/repair cycles, W6-D hardening, and HALO boundary verification are complete. Passing code tests do not establish field or model validation.

## Latest measured coverage

Full pinned Python 3.11 run: **201 passed, 17 skipped, 3 xfailed**; whole-package statement coverage **61% (9,069 statements; 3,574 missed)**. Previous measured checkpoint was 56.05% (8,619 statements; 3,788 missed). State engine measured 97%; API service 74%; calibration promotion gate 99%; MLOps pipelines 99%. Coverage remains below the 75% target. See [RESULT_W3.md](RESULT_W3.md) for separate experiment results.

| A-to-Z technical guide | GENERATED | `output/pdf/FarmTwin_A_to_Z_Project_Guide.pdf`: 153 pages; contents, architecture/class diagrams, agricultural and technical theory, HALO design with explicit stub boundary, evidence/status, and 202 Python/TypeScript source modules cataloged. Reproducible generator `tools/build_project_guide.py`; rendered sample pages visually reviewed. |

## Task results

| Task | Result | Evidence / remaining work |
|---|---|---|
| Phase A disk audit | DONE | [AUDIT_2026-11-29.md](docs/AUDIT_2026-11-29.md), task/status ledgers and test index refreshed. |
| W5-A frontend | PASS1 | npm production build and 42 unit tests passed; live Playwright mobile draw/cancel/degenerate tests and desktop draw regression passed; zoom/reset passed on desktop and mobile, touch pan passed on mobile; serious/critical axe checks passed on desktop and mobile; full live matrix measured 21 passed and 1 expected desktop-only skip. Real backend plot edit/evaluate flow passed; optimization remains visibly NOT CONFIGURED without measured payoff/capex. |
| W5-A setup/documents | PARTIAL | Real PostGIS onboarding reads/writes farms and caller-supplied GeoJSON plots; 8 API/schema checks passed. 12 upload categories support atomic batch persistence, per-file plot/source/date associations, duplicate detection, and explicit parser/review-pending status; frontend unit suite 40 passed, production build passed, and live mobile farm/document-list E2E 1 passed. Category-specific parsing, plot editing now passes against real PostGIS and a live desktop/mobile Playwright check (2 passed); local form draft recovery is tested. Category-specific parsing, crop/soil/water forms, plot removal, and validation corrections remain open. |
| W5-B coach | PARTIAL | PostgreSQL consent, user-data, tombstone, and offline-queue repositories survive session restart. Coach runtime injection, PDF/layout acceptance, and unsourced CVaR mapping remain open. |
| W5-C agents | PARTIAL | Governed registry and safety gates exist; checkpoint event storage survives a database-session restart. Graph-native LangGraph checkpoint/audit wiring, service workers, and full resume integration remain open. |
| W6-A MLOps | PARTIAL | 7 focused tests passed. Stores and training/production pipeline wiring remain incomplete. |
| W6-B vision | PARTIAL | 5 focused tests passed. No permissive weights or field photo dataset supplied; model training NOT RUN. |
| W6-C pilot validation | PARTIAL | 5 focused tests passed. No real multi-season field evidence is linked; `validated` remains false. |
| W6-D hardening | PARTIAL | 3 focused tests passed; tools, privacy/security documentation, runbooks, backup/restore, SBOM, license audit, release status, and measured API load evidence added. Durable consent/export/delete, retention policy, shared limiter, and durable audit storage remain open. |
| FINAL-HALO conformance | PARTIAL | 2 boundary tests pass; all 77 internals remain explicit stubs, as required by R16. See [RESULT_INTEGRATION.md](RESULT_INTEGRATION.md). |
| W2-A engine follow-up | PARTIAL | Three strict Tunis yield, SMT70 irrigation, and daily CC goldens still xfail. Date alignment shows DAP 13 CC matches; earliest measured canopy tolerance failure is DAP 112. |
| Post-D8 payoff / E1â€“E4 audit | PARTIAL | Payoff/CVaR fixture regressions: 12 passed. E1â€“E4 rerun entrypoints now report NOT RUN instead of fixed copied metrics; blockers and individual status are in `RESULT_W0.md` and `RESULT_W2A.md`. |
| W3-EMU real-simulator and D1 comparison | MEASURED; NOT PROMOTED | AquaCrop-OSPy 3.1.2 generated 300 plot-seasons; held-out coverage 0.92; FastTwin SS 0.78088 vs a same-season calibrated multiplier (paired scenario-bootstrap 95% interval 0.75094â€“0.81478); candidate CRPS 0.12921 vs baseline 0.87388; prediction-only ratio 153,204x. Not promoted because only one holdout season and no prior emulator parameter set for stability. Full metadata: `RESULT_W3.md`. |
| Persistence / PostGIS | PARTIAL | Existing migration 0002 persistence tests and new demo runtime are exercised against real PostGIS; demo accounts, plots, zones, jobs, and agent checkpoint events persist. Remaining registry/feature-store/consent/offline queue application wiring and LangGraph-native checkpoint integration remain open. |
| W4-B API | PARTIAL | 49 OpenAPI HTTP operations / 40 paths / 46 JSON 200 schemas; 20 documented V2-10 groups and 11 added HTTP operations. Real REST checks passed for auth, plots, jobs, Today, SSE, and approval; strict contracts and remaining adapters stay open. |
| W3 / W4-A depth checks | PASS1 | 36 focused checks passed. Emulator held-out season coverage 0.8967; 6.37x timing was against a synthetic reference kernel, not AquaCrop. |
| W2-C live providers / W2-B DSSAT | PARTIAL | Real Open-Meteo and NASA POWER two-day responses parsed and saved; SoilGrids returned null for requested clay and its broader provider request timed out. Agmarknet credentials/resource ID and IMD registered files unavailable. Docker is installed, but no DSSAT image or Dockerfile is present. |
| W5-C safety evaluations | PARTIAL | Deterministic release test measured groundedness 1.00 (50/50), prohibited-action refusal 100% (4/4), required tool order, injection boundary, <=3 clarifications, and token reuse/expiry/wrong-args rejection (3/3). PostGIS checkpoint event store survives a session restart; LangGraph checkpointer integration remains open. |
| W6-D hardening tests | PARTIAL | API tests cover invalid PDF sniffing, invalid UTF-8, 25 MiB upload rejection, and rate-limit 429. Real-PostGIS append-only test and automated isolated backup/restore round-trip pass. Shared production limiter/audit remain open. |

## Local demo completion (2026-11-30)

- The real PostGIS seed ran twice in the idempotence integration test; 1 property, 3 plot polygons, and 4 role accounts are present. Credentials remain in the ignored `.env.local-credentials` file.
- The stack started with `scripts/run_all.ps1` and remains running. API health/readiness and frontend HTTP readiness passed.
- Direct PowerShell REST verification returned: health `ok`; readiness/database `ready`/`ok`; migration `0003_demo_data_and_accounts`; 1 property; 3 plots; plot detail HTTP 200; season job `SUCCEEDED`; optimization job `SUCCEEDED`; Coach Today 1 card; agent SSE HTTP 200 with message event; approval `APPROVED`.
- Focused frontend verification through 2026-12-01: unit tests **42 passed**, production build passed; live Playwright mobile draw/persist/evaluate, cancel/degenerate, and desktop draw/persist/evaluate passed. The full 16-case matrix measured 14 passed, 1 expected desktop-only skip, and 1 failure: the final mobile axe setup was rate-limited at `/api/v1/properties` (HTTP 429). Prior desktop/mobile axe check evidence remains, but the full current matrix is NOT fully passing. Touch drawing no longer skips on mobile; screenshots are saved under `docs/screenshots/`.
- The visible UI labels all plots and crop outputs as demo/estimated and the engine as `native engine not reference-matched`; crop yield is not presented.

## D8 crop-engine adapter

The primary crop-engine factory now selects the pinned AquaCrop-OSPy 3.1.2 adapter. Real reference-run measurements are recorded in [RESULT_W2A.md](RESULT_W2A.md): 6 rainfed yield seasons, 6 SMT70 irrigation totals, and 2,069 daily CC values pass their fixture tolerances. The demo explicitly retains `aquacrop_native` with a visible must-show warning. Native strict xfails remain.

## Verification results

- Full pinned Python suite: **173 passed, 17 skipped, 3 xfailed** in 21.91 s.
- Whole-package coverage: **56.05%**, 8,619 statements, 3,788 missed. This is a measured baseline; target 75% remains open.
- Full Ruff scan passes after explicitly excluding archived blueprint copies/prototype; touched active files pass.
- Mypy in Docker (Python 3.11, mypy 1.18.2, `farm_twin`): **317 diagnostics**, under the tightened CI ceiling of 317. Diagnostic file count was NOT MEASURED; Windows host execution remains blocked by Application Control.
- HALO checker: **27 files / 77 stubs**, all docstring/module checklist checks pass. HALO test group: **7 passed, 17 skipped** (optional HALO environment not installed).
- Migration suite: **3 passed** against live PostGIS. Backup/restore exercised with a real database dump; isolated restore contained **67 user tables**. The verification database and local dump were removed.
- API load: **100/100 successful requests**, concurrency 10; p50 **36.5 ms**, p95 **137.2 ms**, p99 **143.8 ms** for health and OpenAPI endpoints on local Compose.
- License audit: no GPL/AGPL/EUPL in-process entries. SBOM contains **120 components**; license verification is explicitly marked `NOT_VERIFIED` where not independently established.
- Mutation-style checks: temporary ET golden and promotion RMSE guard regressions were each caught by their existing tests; original sources were restored.

## NOT RUN and known deviations

- Live provider: Open-Meteo and NASA POWER two-day adapter checks PASS with saved raw fixtures; SoilGrids direct query returned null and full profile timed out; Agmarknet and IMD NOT RUN for missing credentials/resource ID and registered files. See `docs/provider_verification.md`.
- Optional HALO neural training and inference: NOT RUN. The extra requires its Python 3.12+ environment, simulator inputs, and field observations. Inference internals remain intentionally unimplemented.
- Three strict Tunis AquaCrop goldens remain xfailed; the known DAP-13 discrepancy was a calendar alignment artifact. No tolerance was loosened.
- AquaCrop performance target (100 scenarios <1 s; 10 years x 50 x 5 plots <5 min): NOT RUN. The real FastTwin timing is a prediction-only 50-outcome batch comparison and does not establish those workload targets. Payoff fixture regressions were rerun (12 passed); real farm payoff estimates and E1â€“E4 scientific reruns are NOT RUN with exact blockers in `RESULT_W0.md`.
- Agmarknet/IMD live checks: NOT RUN (missing API credentials/resource ID and registered source files). SoilGrids full profile adapter: TIMEOUT at 20 s; saved direct response contains null clay mean. DSSAT container: NOT RUN; `docker images` showed no DSSAT image and checkout contains no DSSAT Dockerfile.
- No local field evidence supports crop/model validation. Keep `validated=false` until reviewed evidence is supplied.
- Full Ruff scan passes after `pyproject.toml` explicitly excludes archived blueprint copies and the archived CVaR prototype; two active demo-app findings were fixed.
- Native Windows mypy remains NOT RUN to completion because Application Control blocks its compiled extension. Docker produced 317 diagnostics and CI now enforces that the full `farm_twin` diagnostic count cannot increase above 317; reducing those diagnostics remains open.
- Production privacy policy and durable consent/export/delete, shared rate limiting, and durable audit persistence require product and deployment contracts.

## Developer next steps

1. Supply multi-season Jodhpur plot boundaries, soil/weather observations, and weighed harvest data; arrange agronomist review.
2. Resolve remaining W4-B science adapters and production contract validation.
3. Decide privacy consent, export/delete, and retention policy, then implement durable storage and production security controls.
4. Resolve the Tunis golden divergence and remaining named acceptance gaps in `docs/PENDING.md`.
5. Implement HALO milestones M0â€“M7 personally per `farm_twin/halo/IMPLEMENTATION_CHECKLIST.md`; keep optional ML packages out of core.

## Commits

- W2-A diagnostics: `f1507ec` â€” `[W2-A] match early evaporation and audit daily fluxes`
- Persistence: `6de78dd` â€” `[PERSISTENCE] add PostGIS stores for mlops and coach`
- W4-B: `f6d31cc` â€” `[W4-B] add V2-10 routes and OpenAPI contracts`
- W3 depth checks: `dea5242` â€” `[W3] add named depth checks and fix GP LOO`
- W2-C: `a43b5e5` â€” `[W2-C] capture live weather provider fixtures`
- W5-C: `dd7509a` â€” `[W5-C] measure agent safety release gates`
- W6-D: `484ba21` â€” `[W6-D] test upload and rate hardening`
- W6-D: `20939fc` â€” `[W6-D] test isolated PostGIS backup restore`
- TYPES/Ruff: `359f58d` â€” `[TYPES] ratchet mypy errors and clear active Ruff findings`
- W3-GATE: `06be106` â€” `[W3-GATE] require identical held-out truth values`
- W6-D verification docs: `7e50829` â€” `[W6-D] record isolated restore verification`
- FINAL reconciliation: `e523aa5` â€” `[FINAL-REPORT] reconcile task evidence and resume state`
- W6-D final evidence and regenerated ledgers: `89a9d5f` â€” `[W6-D] refresh final restore evidence`
- W6-D: `54fb51d` â€” `[W6-D] add hardening and operational verification`
- FINAL-HALO: `fe4f798` â€” `[FINAL-HALO] verify skeleton integration boundaries`
- The final report commit is recorded in Git history and the chat completion summary.
- D8 AquaCrop-OSPy 3.1.2 adapter: `6097acc`; real AquaCrop/FastTwin benchmark script and tests: `04919b3`; benchmark results are recorded in the current post-demo checkpoint commit.
- CI mypy ceiling reduced to the measured Docker count of 317 in the latest checkpoint commit.
- Coverage regression tests and `/scenarios/compare` routing fix are recorded in the latest checkpoint commit.

