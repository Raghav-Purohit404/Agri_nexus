# Farm Digital Twin — Pending Tasks Ledger

> Generated automatically by `tools/gen_status.py` from `tasks.yaml`.
> Total Pending Tasks: 20 / 28

## Wave: WAVE_2

### [W2-A] ENGINE: Composed engine (ET0, layered water balance, AquaCrop, salinity, nutrients, RothC, Tunis golden)
- **Tier**: T1 | **Status**: PASS1
- **Key Files**: `farm_twin/state/engine.py`, `farm_twin/models/et/reference_et.py`, `farm_twin/models/soil/water_balance.py`, `farm_twin/models/crop/aquacrop_native.py`, `farm_twin/models/soil/salinity.py`, `farm_twin/models/soil/nutrients.py`, `farm_twin/models/soil/rothc.py`, `RESULT_W2A.md`
- **Exact Next Step**: PASS2: First divergence DAP 13 (1979-10-27) cc/biomass/yield (11.12 vs 8.93 t/ha) from -9 sentinel derivation & HI/stress coupling

### [W2-B] CROP LIBRARY: Crop library with parameter provenance, analog placeholders, out-of-process DSSAT adapter
- **Tier**: T1 | **Status**: PASS1
- **Key Files**: `farm_twin/models/crop/crop_library.py`, `farm_twin/models/crop/dssat_adapter.py`, `farm_twin/models/crop/README.md`
- **Exact Next Step**: PASS2: Live DSSAT container run (docker/dssat.Dockerfile) & full cultivar catalog

### [W2-C] INGESTION: Provider live verification, report ingestion, Sentinel-2 mixed-pixel policy & HALO hook
- **Tier**: T1 | **Status**: PASS1
- **Key Files**: `farm_twin/data/providers/weather_providers.py`, `farm_twin/data/providers/soil_providers.py`, `farm_twin/data/ingestion/soil_report.py`, `farm_twin/gis/sentinel.py`, `farm_twin/data/README.md`, `farm_twin/gis/README.md`
- **Exact Next Step**: PASS2: Live provider HTTP verification & Sentinel-2 5-day SG smoothing

## Wave: WAVE_3

### [W3-HYD] HYDRAULICS: Emitter q=k*h^x, Hazen-Williams, EU, pump kW/energy, dual-Kc partial wetting
- **Tier**: T1 | **Status**: PASS1
- **Key Files**: `farm_twin/models/hydraulics/drip.py`, `farm_twin/models/hydraulics/README.md`
- **Exact Next Step**: PASS2: Multi-manifold network tree solver & spatial EU

### [W3-SHD] SHADING & PV: 3D obstacles, shadow polygons, Perez PV chain, agrivoltaic strip ground-radiation
- **Tier**: T1 | **Status**: PASS1
- **Key Files**: `farm_twin/models/solar/pv_engine.py`, `farm_twin/models/solar/shading.py`, `farm_twin/models/solar/agrivoltaics.py`, `farm_twin/models/solar/README.md`
- **Exact Next Step**: PASS2: Full daily hourly shading integration with FarmStateEngine

### [W3-ASM] DATA ASSIMILATION: EnKF with inflation/localisation, accepting external initial ensemble
- **Tier**: T1 | **Status**: PASS1
- **Key Files**: `farm_twin/assimilation/enkf.py`, `farm_twin/assimilation/README.md`
- **Exact Next Step**: PASS2: Daily FarmStateEngine coupled state-assimilation loop

### [W3-CAL] CALIBRATION SEAM: CalibrationBackend Protocol, MultiplierBackend, AbcSmcBackend, HaloBackend stub
- **Tier**: T1 | **Status**: PASS1
- **Key Files**: `farm_twin/calibration/backends.py`, `farm_twin/calibration/hierarchy.py`, `farm_twin/calibration/README.md`
- **Exact Next Step**: PASS2: Full hierarchical MCMC/ABC-SMC over all crop parameters

### [W3-GATE] PROMOTION GATE: Persisted promotion gate, leave-one-season-out CRPS, baseline ladder, drift monitor
- **Tier**: T1 | **Status**: PASS1
- **Key Files**: `farm_twin/calibration/promotion_gate.py`
- **Exact Next Step**: PASS2: DB-backed CalibrationRepo persistence & PIT histogram test

### [W3-GP] SPATIAL SOIL GP: Kriging / Gaussian Process soil property mapping with LOO CV
- **Tier**: T2 | **Status**: PASS1
- **Key Files**: `farm_twin/gis/soil_kriging.py`
- **Exact Next Step**: PASS2: Anisotropic Matern 5/2 & multi-depth GP kriging

### [W3-EMU] FASTTWIN EMULATOR: Latin hypercube/Sobol, GBDT/NN, split-conformal intervals, input-range guard
- **Tier**: T1 | **Status**: PASS1
- **Key Files**: `farm_twin/emulator/fast_twin.py`, `farm_twin/emulator/README.md`
- **Exact Next Step**: PASS2: Train FastTwin on 1800 aqua-seasons + E1 100x speedup benchmark

## Wave: WAVE_4

### [W4-A] DECISION & FINANCE: Payoff tables, CVaR MILP, Pyomo + HiGHS, financial metrics, MeasurementRanker
- **Tier**: T2 | **Status**: PASS1
- **Key Files**: `farm_twin/optimization/milp_cvar.py`, `farm_twin/models/finance/cashflow.py`, `farm_twin/voi/value_of_information.py`, `farm_twin/optimization/README.md`
- **Exact Next Step**: PASS2: Multi-year stochastic solver & Pyomo/HiGHS (when highspy allowlisted)

### [W4-B] API & OPERATIONS: 501 operations, RBAC, leased job queue, TS typegen, contract tests, compose
- **Tier**: T2 | **Status**: PASS1
- **Key Files**: `farm_twin/api/routers.py`, `farm_twin/api/jobs.py`, `farm_twin/api/service.py`, `farm_twin/api/README.md`, `farm_twin/db/repositories.py`
- **Exact Next Step**: PASS2: Full 501/TS typegen & SSE streaming load tests

## Wave: WAVE_5

### [W5-A] FRONTEND: React production UI, demo mode banner, split tool, plant spacing & drip views, a11y
- **Tier**: T2 | **Status**: PASS1
- **Key Files**: `frontend/src/App.tsx`, `frontend/src/components/`, `frontend/README.md`
- **Exact Next Step**: PASS2: Install Node 20+, run npm run build & playwright a11y/e2e

### [W5-B] FARM COACH: Welcome, situation questionnaire, Today screen, voice/text, PWA, PDF stake-out sheet
- **Tier**: T2 | **Status**: TODO
- **Key Files**: `farm_twin/coach/service.py`
- **Exact Next Step**: Build Farm Coach vernacular workflow and PDF stake-out sheet generator

### [W5-C] AGENTS: LangGraph supervisor + workers, tool catalogue, durable checkpointing, approval tokens
- **Tier**: T2 | **Status**: TODO
- **Key Files**: `farm_twin/agents/graph.py`, `farm_twin/agents/governance.py`, `farm_twin/agents/evals.py`
- **Exact Next Step**: Implement agent workflow, tool restrictions, and security evals

## Wave: WAVE_6

### [W6-A] MLOPS: Dataset versioning, feature store with leakage tests, model registry, feedback loop T1-T18
- **Tier**: T3 | **Status**: TODO
- **Key Files**: `farm_twin/mlops/registry.py`, `farm_twin/mlops/feature_store.py`
- **Exact Next Step**: Create MLOps pipelines and feedback ledger for error attribution

### [W6-B] VISION: Permissive backbone point-supervised density-map counting, photo protocol, experimental design
- **Tier**: T3 | **Status**: TODO
- **Key Files**: `farm_twin/ml/vision_counting.py`, `farm_twin/ml/experimental_design.py`
- **Exact Next Step**: Build permissive stand counter and field trial power calculator

### [W6-C] VALIDATION: Pilot protocol, immutable pre-registered predictions, skill vs baselines
- **Tier**: T3 | **Status**: TODO
- **Key Files**: `experiments/pilot_protocol.py`
- **Exact Next Step**: Implement validation harness for pre-registered field trial evaluation

### [W6-D] HARDENING: Profiling, load testing, security review, privacy consent/delete, runbooks
- **Tier**: T3 | **Status**: TODO
- **Key Files**: `docs/runbooks/`
- **Exact Next Step**: Perform security and performance audits and write operations runbook

## Wave: FINAL

### [FINAL-HALO] FINAL: HALO Integration Checklist & Verification (RESULT_INTEGRATION.md)
- **Tier**: T1 | **Status**: TODO
- **Key Files**: `RESULT_INTEGRATION.md`
- **Exact Next Step**: Verify all HALO seams and protocols across the repository
