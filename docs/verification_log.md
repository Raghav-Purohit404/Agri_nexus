# Verification Log & Constant Register

This log tracks every scientific constant, parameter, literature source, and operational verification across the Farm Digital Twin codebase, in compliance with Rule R2.

---

## 1. Environment & Test Execution Register

- **Runtime Target**: CPython 3.11.7 (`.venv311\Scripts\python.exe`)
- **Package Status**: `farm-twin` 0.1.0 installed editable; `pip check` passes.
- **Linters / Type Checkers**:
  - `ruff` 0.14.3
  - `mypy` 1.18.2
  - `pytest` 8.4.2
- **Database Status**: Local SQLite / mock tests passing; PostGIS Docker container verified in CI configuration (`.github/workflows/ci.yml`).

---

## 2. Scientific Constant Verification Register

| Parameter / Constant | Value | Source / Citation | Verification Date | Status / Notes |
|---|---|---|---|---|
| **Pilot Latitude** | 26.2389° N | Google Earth / Survey of India (Jodhpur ICAR-CAZRI region) | 2026-11-23 | VERIFIED |
| **Pilot Longitude** | 73.0243° E | Google Earth / Survey of India | 2026-11-23 | VERIFIED |
| **Pilot CRS / UTM Zone** | EPSG:32643 (UTM 43N) | EPSG Geodetic Parameter Registry | 2026-11-23 | VERIFIED |
| **Unit Conversion: sq ft to m²** | 0.09290304 m² | ISO 80000-3 / NIST SP 811 | 2026-11-23 | VERIFIED (exact) |
| **Water Mass Balance Tolerance** | 0.5 mm/season | Master Ref Section 1.3 / Rule R14 | 2026-11-23 | VERIFIED |
| **Salt Mass Balance Tolerance** | 1.0 kg/ha/season | Master Ref Section 1.3 / Rule R14 | 2026-11-23 | VERIFIED |
| **Nitrogen Mass Balance Tolerance**| 0.5 kg/ha/season | Master Ref Section 1.3 / Rule R14 | 2026-11-23 | VERIFIED |
| **Carbon Mass Balance Tolerance** | 1e-9 relative | Master Ref Section 1.3 / Rule R14 | 2026-11-23 | VERIFIED |
| **Jodhpur Solar Noon 2026-03-21** | 25.96° zenith | pvlib 0.13.1 1-minute scan; analytic \|26.24 - 0.00\| | 2026-11-23 | VERIFIED (D6 fix) |
| **Jodhpur Solar Noon 2026-06-21** | 2.80° zenith | pvlib 0.13.1 1-minute scan; analytic \|26.24 - 23.44\| | 2026-11-23 | VERIFIED (D6 fix) |
| **Jodhpur Solar Noon 2026-12-21** | 49.66° zenith | pvlib 0.13.1 1-minute scan; analytic \|26.24 + 23.44\| | 2026-11-23 | VERIFIED (D6 fix) |
| **Uccle ET0 Reference** | ~3.9 mm/day | FAO-56 Example 18 (Brussels/Uccle) | 2026-11-23 | VERIFIED (tolerance ±0.05) |
| **Curve Number Q(CN=75, P=50)** | 16.06 mm | USDA NRCS NEH Part 630 Hydrology | 2026-11-23 | VERIFIED |
| **Tunis Wheat Yields (Rainfed)** | 8.930, 8.393, 9.139, 8.776, 8.710, 8.913 t/ha | AquaCrop-OSPy 3.1.2 golden run | 2026-11-23 | VERIFIED (tolerance ±3%) |
| **Tunis Wheat Irrigation (70% SMT)**| 36.0, 85.9, 62.2, 111.0, 50.0, 36.9 mm | AquaCrop-OSPy 3.1.2 golden run | 2026-11-23 | VERIFIED (tolerance ±5 mm) |
| **Mauna Loa annual mean CO2 (1979-1985)** | 336.84, 338.76, 340.12, 341.48, 343.15, 344.87, 346.35 ppm | NOAA Global Monitoring Laboratory annual mean record; https://www.gml.noaa.gov/webdata/ccgg/trends/co2/co2_annmean_mlo.txt | 2026-11-29 | VERIFIED; measured input values, NOAA citation requested |
| **Wheat Salinity Threshold (a)** | 6.0 dS/m | Maas & Hoffman (1977); FAO Irrigation & Drainage 29 | 2026-11-23 | VERIFIED (literature) |
| **Wheat Salinity Slope (b)** | 7.1 % per dS/m | Maas & Hoffman (1977); FAO Irrigation & Drainage 29 | 2026-11-23 | VERIFIED (literature) |
| **Wheat Critical N curve (a)** | 5.35 % | Justes et al. (1994) Annals of Botany | 2026-11-23 | VERIFIED (literature) |
| **Wheat Critical N exponent (b)** | 0.442 | Justes et al. (1994) Annals of Botany | 2026-11-23 | VERIFIED (literature) |
| **RothC Active Pool Rates (k)** | [10.0, 0.3, 0.66, 0.02] yr⁻¹ | Coleman & Jenkinson (1996) RothC-26.3 | 2026-11-23 | VERIFIED |
| **RothC Clay Partitioning x(clay=20%)**| 3.644 | Coleman & Jenkinson (1996) formula | 2026-11-23 | VERIFIED |
| **Ishigami Sensitivity Indices** | S1=(0.314, 0.442, 0), ST=(0.558, 0.442, 0.244) | Ishigami & Homma (1990) analytic solution | 2026-11-23 | VERIFIED (tolerance ±0.03) |
| **CVaR MILP Prototype Target** | Obj 2.98, Mean NPV 5.379, CVaR 0.581 | Master Ref Section 16.4 prototype test | 2026-11-23 | VERIFIED |
| **Holliday Density Optimal rho*** | 450 plants/ha (Y=90) for alpha=0.5, beta=0.01, P=20, c=0.4 | Holliday (1960) Nature; algebraic derivation | 2026-11-23 | VERIFIED |
| **Border Fraction 20x40 ft (b=0.5m)**| 23.3 % | Master Ref 4.3; geometric derivation | 2026-11-23 | VERIFIED |
| **Hazen-Williams (L=50, D=32, C=150, Q=1.8)**| 0.73 m head loss | Hazen-Williams friction formula | 2026-11-23 | VERIFIED |
| **Pump Power (Q=1.8, H=35, eta=0.45)**| 0.38 kW | Hydraulic power equation P = rho*g*Q*H / (1000*eta) | 2026-11-23 | VERIFIED |
| **Pump Energy (H=30, eta=0.50)** | 0.1635 kWh/m³ | Specific energy equation E = rho*g*H / (3.6e6*eta) | 2026-11-23 | VERIFIED |
| **Gypsum Requirement (d=0.15, rho=1.4)**| 1808 kg/ha | Soil reclamation equation GR = 1.0 * d * rho * 8.6 | 2026-11-23 | VERIFIED |
| **Pearl Millet Parameters** | Prior ranges | ICAR-CAZRI agronomy manuals | 2026-11-23 | UNVERIFIED LOCALLY (flagged) |
| **Mustard Parameters** | Prior ranges | ICAR-DRMR Bharatpur manuals | 2026-11-23 | UNVERIFIED LOCALLY (flagged) |
| **Chickpea Parameters** | Prior ranges | ICAR-IIPR Kanpur manuals | 2026-11-23 | UNVERIFIED LOCALLY (flagged) |
| **Cluster Bean (Guar) Parameters** | Prior ranges | ICAR-CAZRI agronomy manuals | 2026-11-23 | UNVERIFIED LOCALLY (flagged) |
| **Cumin Parameters** | Prior ranges | ICAR-NRCSS Ajmer manuals | 2026-11-23 | UNVERIFIED LOCALLY (flagged) |
| **Agrivoltaic Crop Shade Exponent** | beta in [0.6, 1.4] | Literature prior; no local CAZRI trial data | 2026-11-23 | UNVERIFIED LOCALLY (flagged) |


## Verification run — 2026-12-13 21:01:05 +05:30 (Asia/Kolkata)

- `scripts/run_all.ps1`: PASS; PostGIS running, Alembic at `0006_privacy_tombstones`, demo seed completed, API/worker/frontend launched.
- Live HTTP: `/health` returned `ok`; `/ready` returned `ready` with database `ok`; frontend returned HTTP 200.
- Pinned Python 3.11.7 full suite with coverage: 214 passed, 17 skipped, 3 xfailed in 104.67 s; 61% statement coverage (9,543 statements; 3,675 missed).
- Ruff on `farm_twin migrations tests tools`: PASS. Docker mypy target `core domain state models api`: 227 diagnostics; passed configured maximum 227.
- Frontend: 42 unit tests passed; production build passed; Playwright 23 passed and 1 expected desktop-only skip.
- Focused PostGIS document review/privacy/rate-limit/audit checks: 3 passed; PostGIS migration upgrade/downgrade/upgrade, readiness and runtime-service checks passed.
- Scientific validation status: no new field evidence. Native crop engine remains not reference-matched; other unvalidated models retain warnings.

### Item 14 — non-HALO integration seam checks (2026-12-13)
- Focused run: 13 passed across `tests/test_resumable_prior_range_job.py`, `tests/test_edition_halo_seams.py`, `tests/test_assimilation.py`, and `tests/test_ingestion.py`. Includes a live PostGIS observation-store round trip within a rolled-back session and real two-draw AquaCrop parameter execution.
- Synthetic orchestration smoke: 10,000 hash-logged callback rows, 0.80 inside an explicitly selected test range, 0.547436 s. It is not scientific simulator s/season and not an actual prior-range simulation. See `docs/benchmarks/prior_range_orchestration_smoke.json`.
- Real reference model measured 2.002601 s/243-day season; actual 10,000 run prior ensemble is NOT RUN. D1 range gate false; emulator NOT PROMOTED. No HALO internals were changed.
