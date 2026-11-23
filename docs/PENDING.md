# Farm Digital Twin — Pending Tasks Ledger

> Generated automatically by `tools/gen_status.py` from `tasks.yaml`.
> Total Pending Tasks: 27 / 28

## Wave: WAVE_H

### [WH-SKELETON] HALO SKELETON + SEAMS: types, config, protocols, stubs, B1-B8/A1-A8 tests, pyproject halo extra
- **Tier**: T1 | **Status**: TODO
- **Key Files**: `farm_twin/halo/interfaces.py`, `farm_twin/halo/types.py`, `farm_twin/halo/config.py`, `farm_twin/halo/__init__.py`, `farm_twin/halo/README_HALO.md`, `farm_twin/halo/IMPLEMENTATION_CHECKLIST.md`, `tests/halo/test_types.py`, `tests/halo/test_benchmarks.py`, `RESULT_HALO_SKELETON.md`
- **Exact Next Step**: Create farm_twin/halo package with all required stubs, types, config, protocols, and tests

## Wave: WAVE_0

### [W0-1] BASELINE REPAIR: PV golden fix per D6 (+ 1-minute scan test)
- **Tier**: T1 | **Status**: TODO
- **Key Files**: `farm_twin/models/solar/pv_engine.py`, `tests/test_golden_pv.py`
- **Exact Next Step**: Fix Jodhpur solar noon fixtures and add 1-minute grid scan test

### [W0-2] BASELINE REPAIR: Alembic up/down against real PostGIS & ORM-schema divergence test
- **Tier**: T1 | **Status**: TODO
- **Key Files**: `migrations/env.py`, `tests/test_migrations.py`
- **Exact Next Step**: Add automated ORM-to-Alembic migration consistency check

### [W0-3] BASELINE REPAIR: Fix doc drift, crop validated API status, TEST_INDEX, CI check
- **Tier**: T1 | **Status**: TODO
- **Key Files**: `docs/architecture_decisions/ADR_002_react_frontend.md`, `farm_twin/models/crop/crop_library.py`, `tests/TEST_INDEX.md`
- **Exact Next Step**: Add ADR for React frontend, serve crop validated status from python library

### [W0-4] BASELINE REPAIR: Reproduction scripts under experiments/ (E1-E4, HALO PoC inputs)
- **Tier**: T1 | **Status**: TODO
- **Key Files**: `experiments/reproduce_e1_emulator.py`, `experiments/reproduce_e2_multiplier.py`, `experiments/reproduce_e3_residual_ml.py`, `experiments/reproduce_e4_cvar_planner.py`, `experiments/reproduce_halo_poc_inputs.py`
- **Exact Next Step**: Implement reproducible scripts for E1-E4 and record data/simulator hashes

## Wave: WAVE_1

### [W1-A] PERSONALISATION: FarmerProfile, PreferenceProfile CRRA, ConstraintSet, LocalKnowledge, Zones, Hierarchy
- **Tier**: T1 | **Status**: TODO
- **Key Files**: `farm_twin/personalization/profile.py`, `farm_twin/personalization/constraints.py`, `farm_twin/personalization/knowledge.py`, `farm_twin/zones/layout.py`, `farm_twin/state/hierarchy.py`, `farm_twin/state/coupling.py`
- **Exact Next Step**: Build personalization domain models, zone conservation invariants, and coupling registry

### [W1-B] SPACING: C1-C14 taxonomy, CropSpacingProfile, planting points in polygon, CC0, Holliday/Duncan
- **Tier**: T1 | **Status**: TODO
- **Key Files**: `farm_twin/spacing/taxonomy.py`, `farm_twin/spacing/profile.py`, `farm_twin/spacing/engine.py`, `farm_twin/spacing/density.py`, `farm_twin/spacing/stakeout.py`
- **Exact Next Step**: Implement spacing taxonomy, profile library, point generator, and yield-density fitters

## Wave: WAVE_2

### [W2-A] ENGINE: Composed engine (ET0, layered water balance, AquaCrop, salinity, nutrients, RothC, Tunis golden)
- **Tier**: T1 | **Status**: TODO
- **Key Files**: `farm_twin/state/engine.py`, `farm_twin/models/et/reference_et.py`, `farm_twin/models/soil/water_balance.py`, `farm_twin/models/crop/aquacrop_native.py`, `farm_twin/models/soil/salinity.py`, `farm_twin/models/soil/nutrients.py`, `farm_twin/models/soil/rothc.py`
- **Exact Next Step**: Assemble composite daily simulation engine with R14 mass-balance enforcement

### [W2-B] CROP LIBRARY: Crop library with parameter provenance, analog placeholders, out-of-process DSSAT adapter
- **Tier**: T1 | **Status**: TODO
- **Key Files**: `farm_twin/models/crop/crop_library.py`, `farm_twin/models/crop/dssat_adapter.py`
- **Exact Next Step**: Add parameter-level provenance to crop definitions and implement DSSAT runner

### [W2-C] INGESTION: Provider live verification, report ingestion, Sentinel-2 mixed-pixel policy & HALO hook
- **Tier**: T1 | **Status**: TODO
- **Key Files**: `farm_twin/data/providers/weather_providers.py`, `farm_twin/data/providers/soil_providers.py`, `farm_twin/data/ingestion/soil_report.py`, `farm_twin/gis/sentinel.py`
- **Exact Next Step**: Verify providers, add sub-pixel plot mixed-pixel logic, and hook to HALO observation store

## Wave: WAVE_3

### [W3-HYD] HYDRAULICS: Emitter q=k*h^x, Hazen-Williams, EU, pump kW/energy, dual-Kc partial wetting
- **Tier**: T1 | **Status**: TODO
- **Key Files**: `farm_twin/models/hydraulics/drip.py`
- **Exact Next Step**: Implement hydraulic network simulation, pump sizing, and partial wetting

### [W3-SHD] SHADING & PV: 3D obstacles, shadow polygons, Perez PV chain, agrivoltaic strip ground-radiation
- **Tier**: T1 | **Status**: TODO
- **Key Files**: `farm_twin/models/solar/pv_engine.py`, `farm_twin/models/solar/shading.py`, `farm_twin/models/solar/agrivoltaics.py`
- **Exact Next Step**: Extrude 3D obstacles, compute sun fractions, and model agrivoltaic radiation

### [W3-ASM] DATA ASSIMILATION: EnKF with inflation/localisation, accepting external initial ensemble
- **Tier**: T1 | **Status**: TODO
- **Key Files**: `farm_twin/assimilation/enkf.py`
- **Exact Next Step**: Implement EnKF update step with support for HALO posterior initial ensembles

### [W3-CAL] CALIBRATION SEAM: CalibrationBackend Protocol, MultiplierBackend, AbcSmcBackend, HaloBackend stub
- **Tier**: T1 | **Status**: TODO
- **Key Files**: `farm_twin/calibration/backends.py`, `farm_twin/calibration/hierarchy.py`
- **Exact Next Step**: Define CalibrationBackend protocol and implement Multiplier and ABC-SMC backends

### [W3-GATE] PROMOTION GATE: Persisted promotion gate, leave-one-season-out CRPS, baseline ladder, drift monitor
- **Tier**: T1 | **Status**: TODO
- **Key Files**: `farm_twin/calibration/promotion_gate.py`
- **Exact Next Step**: Implement promotion gate comparing candidates against baseline ladder with PIT checks

### [W3-GP] SPATIAL SOIL GP: Kriging / Gaussian Process soil property mapping with LOO CV
- **Tier**: T2 | **Status**: TODO
- **Key Files**: `farm_twin/gis/soil_kriging.py`
- **Exact Next Step**: Implement spatial interpolation with leave-one-out cross validation

### [W3-EMU] FASTTWIN EMULATOR: Latin hypercube/Sobol, GBDT/NN, split-conformal intervals, input-range guard
- **Tier**: T1 | **Status**: TODO
- **Key Files**: `farm_twin/emulator/fast_twin.py`
- **Exact Next Step**: Build FastTwin surrogate model with mandatory range guard and conformal calibration

## Wave: WAVE_4

### [W4-A] DECISION & FINANCE: Payoff tables, CVaR MILP, Pyomo + HiGHS, financial metrics, MeasurementRanker
- **Tier**: T2 | **Status**: TODO
- **Key Files**: `farm_twin/optimization/milp_cvar.py`, `farm_twin/models/finance/cashflow.py`, `farm_twin/voi/value_of_information.py`
- **Exact Next Step**: Implement zone payoff generator, exact CVaR MILP formulation, and VOI ranker

### [W4-B] API & OPERATIONS: 501 operations, RBAC, leased job queue, TS typegen, contract tests, compose
- **Tier**: T2 | **Status**: TODO
- **Key Files**: `farm_twin/api/routers.py`, `farm_twin/api/jobs.py`, `farm_twin/api/service.py`
- **Exact Next Step**: Complete API endpoints, RBAC policies, and leased background worker

## Wave: WAVE_5

### [W5-A] FRONTEND: React production UI, demo mode banner, split tool, plant spacing & drip views, a11y
- **Tier**: T2 | **Status**: TODO
- **Key Files**: `frontend/src/App.tsx`, `frontend/src/components/`
- **Exact Next Step**: Wire React frontend to real backend API endpoints and add zone split tool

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
