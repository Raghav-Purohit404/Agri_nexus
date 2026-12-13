# Farm Digital Twin — Edition 1 Verification and Handoff Report

**Verification date:** 2026-12-13 (Asia/Kolkata)
**Disposition:** PARTIAL — the Python application foundation and recent onboarding/spatial/privacy items pass the measured checks listed below. Edition 1 scientific and production acceptance is not complete. No field validation is claimed.

## Measured verification

| Check | Result |
|---|---|
| `scripts/run_all.ps1` | Passed; PostGIS healthy, migration and demo seed completed, API/worker/frontend launched |
| `GET /health` | `ok` |
| `GET /ready` | `ready`; database `ok`; migration `0006_privacy_tombstones` |
| Frontend | HTTP 200; title `Fieldnote · Farm plot planner` |
| Full pinned Python 3.11 suite | **214 passed, 17 skipped, 3 xfailed** in 104.67 s |
| Whole-package statement coverage | **61%**; 9,543 statements, 3,675 missed (75% target not reached) |
| Ruff | `ruff check farm_twin migrations tests tools` passed |
| Docker mypy | 1.18.2 on `farm_twin/core`, `domain`, `state`, `models`, and `api`: **227 diagnostics**, passed at CI ceiling 227; this is a targeted ratchet, not a clean typing result |
| Frontend unit tests | 42 passed |
| Frontend production build | Passed (Vite build; 95 modules) |
| Live Playwright matrix | 23 passed, 1 expected desktop-only skip; includes geographic map coordinate/CRS behavior |
| Real PostGIS focused checks | Category document review/privacy/rate limit: 3 passed; migration upgrade/downgrade/upgrade passed; readiness/runtime service tests passed |

The local stack was left running. Tests requiring persistence used the real PostGIS container.

## Implemented items in this continuation

1. **Onboarding:** category parsers/review candidates for soil reports, water quality and yield history; OCR is low confidence and confirmation-gated; crop/soil/water form fields; consent and document/plot lifecycle actions.
2. **Geographic boundary drawing:** Leaflet basemap; geographic geometry comes from map events; explicit `pyproj` transformation EPSG:4326 → EPSG:32643; no screen-pixel coordinate inference; Playwright coverage.
3. **Shared controls and privacy:** PostgreSQL-backed shared limiter, durable append-only audit, consent/export/delete routes, tombstoned plot/property identifiers and real PostGIS tests.
4. **Quality ratchets:** Docker mypy starts with core/domain/state/models/api at the measured 227 ceiling. CI is configured to enforce it. Coverage is 61%, below target; remaining work requires useful tests, not adjusted assertions.
5. **Records:** task ledger, status ledger, generated STATUS/PENDING, implementation status, verification log, changelog and this report updated from measured results.

Five separate commits were created, one per requested item.

## Scientific implementation and validation status

The repository contains Python scientific modules for domain/state, ET0 and soil water, crop simulation, soil carbon/nutrients/salinity, solar, GIS and finance. The full suite and supplied fixture tests passed in this run. Software fixture tests are not a substitute for field validation.

- Native crop engine readiness still reports `must_show: native engine not reference-matched`.
- Passing the wheat fixture does not validate non-wheat crops. Regional crop parameters that lack evidence remain unverified/placeholders.
- Agrivoltaic crop response, shading effects on crop microclimate, and water response remain experimental/unvalidated.
- Soil chemistry, hydraulic and nutrient predictions require plot-specific measurements and calibration. Missing data are not represented as measured values.
- Financial calculations require configurable versioned market/tariff/cost assumptions. This run does not establish local economic accuracy.
- Coverage and typing remain incomplete: 61% package coverage and 227 targeted mypy diagnostics.
- No independent field-validation dataset, agronomist acceptance, or production security review was available or claimed.

## External integrations

- PostGIS 16 was available locally and used.
- `/ready` reported Open-Meteo, NASA POWER and SoilGrids configured; Agmarknet and IMD not configured. Readiness does not prove a provider query succeeded during this verification pass.
- The map uses OpenStreetMap basemap tiles and attribution; availability depends on external tile service.
- OCR does not make extracted values authoritative; manual review is required.
- HALO remains an optional stub boundary. No HALO internals were implemented.

## Known limitations and next step

The UI/API and scientific components are a working research foundation, not a validated farm advisory or production release. Continue with **P09 — State Engine** only after reviewing its build prompt and the acceptance blockers in `docs/PENDING.md`; maintain the separation between coded, tested, integrated and scientifically validated status.
