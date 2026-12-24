# Model Decisions, Decided Conflicts, and Overrides

This document records architectural decisions, spec conflict resolutions, overrides, and honest model limitations for the Farm Digital Twin repository.

---

## Decided Conflicts and Overrides (D1 – D8)

### D1: Residual ML Minimum Data and Promotion Gate Ladder
- **Conflict**: V2 Table T1 ("start at >= 30 outcomes") and Master Ref 15.5 ("refuse below 30") vs. Build-Your-Own 4.3 (Experiment E3).
- **Decision / Override**: Gated at several hundred pooled plot-seasons AND must beat the calibrated multiplier baseline on season-blocked holdout.
- **Promotion Gate Ladder**:
  $$\text{Generic Baseline} \to \text{Multiplier Baseline} \to \text{Calibrated Physical Model} \to \text{Hybrid ML Model}$$
- **Skill Score Gate**:
  $$SS = 1 - \frac{\text{RMSE}_{\text{candidate}}}{\text{RMSE}_{\text{best\_simpler\_baseline}}} > 0$$
  Candidate must achieve $SS > 0$ on season-blocked holdout to be considered for promotion.

### D2: HALO Packaging and Python Version Compatibility
- **Context**: `sbi 0.27` and `BayesFlow 2.1` require Python $\ge 3.12$, while core repository is pinned to Python 3.11.
- **Decision / Override**: HALO is packaged as an optional `pyproject.toml` extra `halo` with its own lockfile and optional installation profile. Core runtime (`farm_twin` without extra) must NEVER import `torch`, `sbi`, `bayesflow`, or `lampe` unconditionally. All torch tensor types must be guarded under `typing.TYPE_CHECKING`.

### D3: AquaCrop-OSPy Simulator Pinning for Experiments E1–E4
- **Context**: Experiments E1–E4 in Build-Your-Own App. D were run on `AquaCrop-OSPy 3.1.0` and never re-run on `3.1.2`.
- **Decision / Override**: Experiments E1–E4 are committed as hash-pinned regression scripts under `experiments/`. Any numerical deviations between 3.1.0 and 3.1.2 must be recorded and explicitly flagged in the experiment output manifests.

### D4: Status of HALO PoC
- **Context**: The HALO PoC in HALO Section 6 uses same-simulator synthetic data for a single crop (wheat) and single site (Tunis weather).
- **Decision / Override**: The PoC motivates the architecture and establishes baseline information recovery across sparse observation sets, but does NOT validate real-world transfer or cross-simulator accuracy. It is treated strictly as milestone M1.

### D5: Frontend Architecture (React Supersedes Streamlit)
- **Context**: Master Ref section suggests Streamlit first, whereas V2 ADR and repository layout specify React + Vite.
- **Decision / Override**: React (`frontend/`) is the primary, production user interface. Streamlit (`farm_twin/ui/demo_app.py`) is retained exclusively as an internal scientific demo / inspection harness. ADR recorded in `docs/architecture_decisions/ADR_002_react_frontend.md`.

### D6: Solar Position & PV Golden Fixture Fix
- **Context**: Blueprint Jodhpur solar noon zenith values (26.20°, 5.39°, 50.00°) failed against high-resolution solar position calculations.
- **Root Cause**: Jodhpur (73.0243° E) is ~9.48° west of the IST meridian (82.5° E), shifting true solar noon to ~12:36–12:45 IST. The values 26.20°, 5.39°, 50.00° represent hourly-clock-sampled minima, not true solar noon.
- **Decision / Override**: Fixtures record both values explicitly with tolerance $\pm 0.1^\circ$:
  - `true_solar_noon_zenith_deg` (1-minute solar grid scan):
    - `2026-03-21`: $25.96^\circ$
    - `2026-06-21`: $2.80^\circ$ (Analytic: $|26.24^\circ - 23.44^\circ| = 2.80^\circ$)
    - `2026-12-21`: $49.66^\circ$ (Analytic: $26.24^\circ + 23.44^\circ = 49.68^\circ$)
  - `hourly_min_zenith_deg` (hourly sampled):
    - `2026-03-21`: $26.20^\circ$
    - `2026-06-21`: $5.39^\circ$
    - `2026-12-21`: $50.00^\circ$

### D7: Calibration Inference Seams
- **Context**: HALO replaces traditional calibration, but HALO internals are initially an empty skeleton.
- **Decision / Override**: Implement `CalibrationBackend` Protocol in `farm_twin/calibration/backends.py`. Provide production fallbacks:
  1. `MultiplierBackend`: Yield-gap multiplier $Y_{\text{obs}} = f \cdot Y_{\text{sim}} \cdot e^\epsilon$, $\hat{f} = \exp\left(\frac{n}{n+k}\text{mean}\log(Y_{\text{obs}}/Y_{\text{sim}})\right), k \approx 3$.
  2. `AbcSmcBackend`: Sequential Monte Carlo ABC with adaptive tolerances.
  3. `HaloBackend`: Stub delegating to fallback until HALO extra is trained and active.

### D8: Reference crop engine
- **Decision**: AquaCrop-OSPy 3.1.2 (Apache-2.0) is the primary Level-1 crop engine behind a stable adapter. `aquacrop_native` remains experimental until it passes the reference goldens and always carries `must_show: native engine not reference-matched` on outputs.
- **Evidence boundary**: This selects the implementation and version; it does not claim AquaCrop-OSPy reproduces the local Tunis fixtures until the reference adapter tests pass.

---

## Core Operational Limitations and Honest Flags

| Area | Current Decision | Fidelity / Status | Evidence or Unresolved Work |
|---|---|---|---|
| Provenance | 5-way provenance (MEASURED, IMPORTED, ESTIMATED, MODEL_PREDICTED, MISSING). | Contract implemented | DB triggers enforce immutability and forbid MODEL_PREDICTED in observation tables. |
| ET0 | FAO-56 Penman–Monteith (daily); Hargreaves fallback flagged ESTIMATED. | Tested against Uccle golden | Requires full multi-year station validation. |
| Soil Water Balance | Layered 10-step bucket with back-pressure, two-stage evaporation, REW. | Coded & unit tested | Capillary rise default OFF; needs field-calibrated Ksat. |
| Crop Engine | AquaCrop-style 16-step daily cycle; Wheat configured; others placeholders. | Tunis wheat golden verified | Analog crops (pearl millet, mustard, cumin, chickpea) flagged `validated=false`. |
| Salinity | Maas-Hoffman yield reduction, S0 salt mass, SAR, leaching requirement. | Empirical / literature | Must carry `unvalidated_locally` flag in UI and APIs. |
| Nutrients | Justes dilution curve, N mineral/organic pools, P/K empirical. | Literature constants | Rate constants carry prior flags. |
| RothC Carbon | 5-pool monthly model (DPM, RPM, BIO, HUM, IOM). | Unit tested | Plant cover factor $c=0.6/1.0$ switch default ON. |
| Solar & Agrivoltaics | Perez transposition, Faiman PV, 3D obstacle shadows, strip SVF. | PV golden verified | Agrivoltaic yield response carries undismissable `agrivoltaic_unvalidated` flag. |
| Optimization | Pyomo + HiGHS exact CVaR MILP; CP-SAT labour scheduler. | Prototype verified (21 ms) | Budget, power window, and chance constraints enforced. |
| Data Ingestion | Open-Meteo, NASA POWER, SoilGrids, Sentinel-2 mixed-pixel policy. | Provider contracts coded | Sub-pixel plots (< 100 m²) flagged with inflated variance; never reported pure. |
- D8 (2026-11-29): D1 specifies “several hundred” pooled plot-seasons without an exact count; the T1 pipeline therefore requires an explicit `min_plot_seasons` from its evaluator and has no fabricated default. It still requires positive skill against the best simpler model.

### 2026-12-12 operational decisions

- Uploaded soil reports, water analyses, and yield histories use separate category parsers. Extracted values remain review candidates; parser output never creates an observation. OCR image candidates carry low confidence and require explicit human confirmation. Scanned PDF rasterization is unavailable and is reported as an ingestion limitation.
- Plot boundaries are drawn from basemap geographic coordinates (WGS84 / EPSG:4326). The API validates/project-transforms to the local UTM zone with `pyproj` for area calculations; the client never derives coordinates from screen pixels. OpenStreetMap basemap tiles are an external service and are shown with attribution.
- API request counters are persisted in PostgreSQL so limits are shared across processes. Audit rows are append-only at the database boundary. `/health` and `/ready` bypass application request throttling so deployment probes remain available.
- Privacy export includes the account's workspace records and uploaded source files. Deletion removes documents and user payload; if append-only observations reference a plot, its geometry and area are scrubbed and a tombstone is retained. Consent and audit history remain. Backup retention and deletion from external services require deployment policy and are not claimed as implemented.
- Migration-cycle tests use a temporary schema on the real PostGIS database, isolating rollback from farmer data and immutable observations.
- Docker mypy now gates the same `core`, `domain`, `state`, `models`, and `api` scope at 227 diagnostics, down from 249 measured before this type cleanup. This staged ratchet does not imply full-package typing; the wider package remains under separate cleanup.


### D9: Default Crop Engine After Native Golden Divergence
- **Evidence**: `RESULT_W2A.md` records native yield, SMT70 irrigation, and daily canopy-cover tolerance failures after repeated diagnoses; strict xfails remain. AquaCrop-OSPy 3.1.2 passes the bundled reference wheat fixtures.
- **Decision**: AquaCrop-OSPy is the only default for API simulation workers. The native implementation is experimental and requires both explicit engine request and `FARM_TWIN_ALLOW_EXPERIMENTAL_NATIVE_ENGINE=true`. No automatic engine fallback. Fixture matching is not field validation.


### D10: Non-HALO residual and deployment gates

- Residual training uses an operational minimum of 300 identified plot-seasons,
  with whole seasons reserved for calibration. Evaluators can require more.
- Promotion compares paired untouched seasons against the strongest generic,
  multiplier and calibrated physical baseline.
- Research database roles are optional in the local demo and separately
  provisioned for deployments requiring isolation.
