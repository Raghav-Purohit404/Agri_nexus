# Edition 1 implementation status (P01–P16)

**Last updated:** 2026-12-13 21:01:05 +05:30 (Asia/Kolkata). The timestamp reflects the measured environment time during this verification pass.

Status terms are distinct: **coded** means source exists; **tested** means the listed tests passed; **integrated** means a real service or application boundary was exercised; **validated** requires accepted scientific or field evidence. No scientific model is marked validated solely from software tests.

## Edition 1 verification snapshot

| Area | Measured status |
|---|---|
| Python suite | 214 passed, 17 skipped, 3 xfailed; 104.67 s, Python 3.11.7 in `.venv311` |
| Python coverage | 61%: 9,543 statements, 3,675 missed; target 75% not reached |
| Ruff | `ruff check farm_twin migrations tests tools` passed |
| Mypy | Docker mypy 1.18.2 targeted at core/domain/state/models/api: 227 diagnostics, checker passed at ceiling 227. Whole-package mypy is not claimed. |
| Frontend | 42 unit tests passed; production build passed; live Playwright 23 passed and 1 expected desktop-only skip |
| PostGIS/API | `scripts/run_all.ps1` passed; migration 0006 active; `/health` = `ok`, `/ready` = `ready` with database `ok`; frontend HTTP 200 |
| Current deployment | Local PostGIS, API, worker, and frontend left running. Demo seed has one illustrative property, three plots, and generated demo accounts. |

See `docs/verification_log.md` and `docs/UPDATE_LOG.md` for evidence and execution details. Real PostGIS was used for database-dependent checks; it was not mocked.

## Stage status

| Stage | Implementation status | Evidence and remaining acceptance work |
|---|---|---|
| P01 Core domain | Coded; included in passing suite | Domain contracts and provenance are exercised. Scientific validation remains separate. |
| P02 Database | Coded and integrated | Real PostGIS migration cycle, ORM/schema and API tests passed. Production backup/restore and deployment are separate operational acceptance. |
| P03 GIS/providers/ingestion | Coded; partially integrated | Explicit WGS84 to UTM 43N conversion and data review foundations exist. External provider use depends on service credentials/availability. |
| P04 ET0/water | Coded; tested | Reference and water-balance tests are in the full passing suite. Farm-specific parameterization and field validation remain outstanding. |
| P05 Crop | Coded; tested, not field validated | Wheat reference fixtures are present. The native crop engine remains labelled not reference-matched; wheat fixtures do not validate other crops. |
| P06 Soil chemistry/carbon | Coded; tested at module level | Missing and uncertain inputs must remain explicit. Local soil calibration and experimental validation are unavailable. |
| P07 Solar/agrivoltaics | Solar foundations tested; crop response experimental | Jodhpur solar fixture tests are included. Agrivoltaic crop response and local microclimate effects are not validated. |
| P08 Finance | Coded; tested | Scenario inputs are explicit; no market price/tariff defaults are asserted. Locally sourced assumptions are required for decisions. |
| P09 State engine | Partial | State/coupling foundations exist; full FarmState coupling and replay acceptance remain. |
| P10 Uncertainty | Partial | Sampling and propagation foundations exist; calibrated joint inputs and empirical coverage remain. |
| P11 Calibration/ML | Partial | Candidate methods and gates exist; independent season evidence and promotion criteria remain. |
| P12 Optimization/VOI | Partial | Optimization formulations exist; solver-backed, measured decision wiring remains. |
| P13 Feedback loop | Partial | Lifecycle foundations exist; complete persistent operational learning loop remains. |
| P14 Tools/agents | Partial | Governance boundaries exist; complete durable workflow/evaluation acceptance remains. Agents/UI call services; they do not compute science. |
| P15 API/UI | Partially integrated | FastAPI and React/TypeScript interface exist. This is not a claim that the entire scientific platform is production complete. |
| P16 Hardening/evaluations | Partial | Shared DB-backed limiter, append-only audit, privacy consent/export/delete and readiness checks are implemented and exercised. Security review and production operations acceptance remain. |

## Recent implementation items

- Category-specific soil, water-quality and yield-history document parsing produces review candidates. OCR-derived values are low confidence and require user confirmation; uploaded values are not silently converted into observations.
- Onboarding includes crop, soil and water fields and explicit consent and privacy actions.
- Boundary drawing uses a Leaflet basemap and geographic events; `pyproj` explicitly transforms EPSG:4326 to EPSG:32643. The application does not infer coordinates from screen pixels.
- Shared rate limits are PostgreSQL-backed. Audit records are durable and append-only. Privacy deletion removes user payloads and tombstones identifying plot/property geometry while retaining append-only observations.
- Mypy CI checks core/domain/state/models/api in Docker at the measured maximum of 227 diagnostics. Coverage work remains below the 75% target.

## Scientific limitations and unverified components

- No farm field dataset or independent field-validation evidence was supplied in this run.
- Wheat fixture success does not validate other crop parameters; several regional crop configurations remain placeholders or unverified.
- Agrivoltaic crop response is experimental. Solar geometry and generation are distinct from crop response, microclimate and water effects.
- Soil hydraulic, chemical, nutrient and carbon parameters are not fabricated when missing; local reports and calibration are required.
- Provider readiness is not equivalent to successful current data retrieval. Agmarknet and IMD are not configured in this runtime; other providers remain subject to actual provider behavior.
- OCR/scanned-document extraction remains confirmation-gated and is not a verified measurement source.
- The API/UI and service tests do not establish security certification, production suitability, scientific validation or agronomic recommendation validity.
- HALO internals remain unimplemented; do not modify `farm_twin/halo/` beyond its stub boundary.

## Next stage

**P09** is the next architecture stage after this Edition 1 foundation. Before extending, review `docs/PENDING.md`, model fidelity decisions, and the remaining evidence/validation requirements.
