# Developer Action Items & Required Developer Inputs

This document tracks all external dependencies, credentials, services, real-world data, and expert sign-offs required from the developer or domain specialists.

---

## 1. Local Services & Container Daemons
- [x] **Docker PostGIS 16 Daemon (W0-2)** — verified healthy on 2026-11-29; live migration tests passed (3).
  - Command: `docker compose up -d postgis`
  - Connection string: `postgresql+psycopg://farm_twin:farm_twin_local_dev@localhost:5432/farm_twin`
  - Validation: Run `pytest tests/test_migrations.py` to verify live upgrade, downgrade, and ORM schema divergence.

## 2. API Keys & Provider Accounts (Wave 2-C / Wave 4-B)
- [ ] **Open-Meteo**: Commercial API key if exceeding standard non-commercial rate limits (default free endpoint works for pilot tests).
- [ ] **NASA POWER**: No authentication required; verify institutional rate limits.
- [ ] **Copernicus Data Space Ecosystem (CDSE)**: CDSE S3 / OData credentials for automated Sentinel-2 L2A tile downloads.
- [ ] **SoilGrids (ISRIC)**: REST API endpoint verification for pilot coordinates (26.2389 N, 73.0243 E).

## 3. Real Field Data & Calibration Datasets (Wave 6-C / Rule R1 / V2-15)
- [ ] **Jodhpur Pilot Site Boundary Polygons**: Ground-truth coordinates for Plots 1, 2, 3 (800 / 600 / 1300 sq ft).
- [ ] **Soil Core Lab Results**: Measured bulk density, texture (sand/silt/clay fractions), organic carbon (SOC %), electrical conductivity ($EC_e$), pH.
- [ ] **Weather Station On-Site Telemetry**: Local tipping-bucket rain gauge and temp/RH sensor stream for gap-filling Open-Meteo.
- [ ] **Harvest Yield & Biomass**: End-of-season weighed dry grain yield and harvest index. (`validated` status stays `false` until this is ingested).

## 4. Domain & Agronomist Sign-offs (Wave 1-B / Wave 2-B)
- [ ] **Rajasthan Arid Crop Spacing**: Verify default in-row and between-row spacings for pearl millet (bajra), cluster bean (guar), moth bean, mustard, and cumin.
- [ ] **Salinity Thresholds**: Verify Maas-Hoffman threshold ($EC_e$) and slope ($b$) for local pearl millet and mustard cultivars.
- [ ] **Gypsum Requirement**: Local agricultural university agronomy extension formula for alkali reclamation in Jodhpur soils.

## 5. HALO Implementation Sequence (README_HALO.md)
When training the neural amortized posterior with PyTorch >= 2.2 / Python >= 3.12:
- [ ] **M0**: Prior transforms and hyperpriors (`prior.py`)
- [ ] **M1**: PoC Same-Simulator Wheat Benchmark (`poc_baseline.py`)
- [ ] **M2**: Set Transformer observation encoder (`encoder.py`, `tokenizer.py`)
- [ ] **M3**: Flow Matching / Normalizing Flow posterior (`flows.py`)
- [ ] **M4**: Context conditioning with soil/climate/management (`context.py`)
- [ ] **M5**: Simulation-based calibration & TARP coverage verification (`diagnostics.py`)
- [ ] **M6**: Multi-level hierarchical pooling across plots (`hierarchy.py`)
- [ ] **M7**: Active sensing EIG & EVSI ranking (`design.py`)

## 6. Remaining Developer/Product Inputs
- [x] **Live provider verification**: Open-Meteo and NASA POWER returned two-day HTTP 200 fixtures and parsed through adapters; SoilGrids direct HTTP 200 returned null clay mean and full profile call timed out. Evidence: `docs/provider_verification.md` and fixture manifest. Agmarknet NOT RUN (API key/resource ID absent); IMD NOT RUN (registered files absent).
- [x] **Local demo runtime acceptance**: seeded the DEMO Jodhpur property idempotently in real PostGIS; live API and desktop/mobile planner checks run; simulation and optimization jobs both SUCCEEDED; Coach Today, Fake LLM SSE, and approval returned successfully. Evidence: `docs/RUN_NOW.md` and `docs/screenshots/`.
- [ ] **W4-B full API acceptance**: OpenAPI currently measures 46 HTTP operations across 37 paths, 20 V2-10 service groups, 11 added routes, and 44 JSON 200 schemas. Strict per-operation response contracts and remaining science adapters are still open.
- [ ] **Field-validation evidence**: plot boundaries, soil lab samples, on-site weather, and weighed harvest outcomes across seasons. Until supplied and reviewed, model `validated` flags remain false.
- [ ] **Privacy policy and durable workflows**: choose consent record, export/delete scope, and retention schedule; then implement persistence and backup deletion behavior against those approved contracts.
- [ ] **MLOps/vision evidence**: provide reviewed permissive model weights and field photo datasets before training/count evaluation.
- [ ] **Production deployment controls**: provide identity provider, secret manager, shared rate limiter, and durable append-only audit store.
- [ ] **HALO**: implement milestones M0–M7 personally per `farm_twin/halo/IMPLEMENTATION_CHECKLIST.md`; the integration report confirms all 77 internals remain stubs.

## Current measured status (2026-12-13)

- Full Python suite: 258 passed, 17 skipped, 3 xfailed; 70% coverage. Continue meaningful tests toward 75%.
- Frontend: 46 unit tests, production build, and Playwright desktop/mobile matrix passed (25 passed, 1 expected desktop-only skip); serious/critical axe findings 0.
- PostGIS/API/frontend stack is running; health and readiness return healthy and the reference AquaCrop engine is active.
- Full mypy after the latest item is NOT RUN: local extension blocked by Windows Application Control and mounted Docker attempt ended without output. Hosted CI and `pip-audit` NOT RUN.
- Legacy reports above are historical where dated; consult `FINAL_REPORT.md` for the current measured handoff.

## Real inputs still required

- Surveyed plot boundaries; plot-specific soil laboratory values; on-site weather; measured harvest yields/biomass across seasons; agronomist review of regional crop spacing, salinity thresholds and gypsum formula.
- Sourced and versioned tariff, mandi price, input cost and subsidy assumptions before financial recommendations.
- Agmarknet API credentials/resource ID; registered IMD files and variable map; malware scanning service; deployment identity/secrets configuration and production review.
- Contiguous ten-year weather forcing and accepted parameter draws for long-horizon/prior-range simulator jobs.
- HALO internals M0–M7 are developer-owned and remain stubs. No implementation was done here.
