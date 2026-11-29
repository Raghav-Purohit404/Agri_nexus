# Farm Digital Twin — Pending Tasks Ledger

> Generated automatically by `tools/gen_status.py` from `tasks.yaml`.
> Total Pending Tasks: 20 / 29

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
- **Tier**: T2 | **Status**: PARTIAL
- **Key Files**: `farm_twin/api/routers.py`, `farm_twin/api/jobs.py`, `farm_twin/api/service.py`, `farm_twin/api/README.md`, `farm_twin/db/repositories.py`
- **Exact Next Step**: Count V2-10 operations, complete missing routes/type generation/contract tests; load test and upload audit

## Wave: WAVE_5

### [W5-A] FRONTEND: React production UI, demo mode banner, split tool, plant spacing & drip views, a11y
- **Tier**: T2 | **Status**: PASS1
- **Key Files**: `frontend/src/App.tsx`, `frontend/src/components/`, `frontend/README.md`
- **Exact Next Step**: Verify required draw -> paint -> drip -> evaluate -> optimise flow and plant-spacing service data provenance

### [W5-B] FARM COACH: Welcome, situation questionnaire, Today screen, voice/text, PWA, PDF stake-out sheet
- **Tier**: T2 | **Status**: PARTIAL
- **Key Files**: `farm_twin/coach/questionnaire.py`, `farm_twin/coach/today.py`, `farm_twin/coach/i18n.py`, `farm_twin/coach/explain.py`, `farm_twin/coach/confidence.py`, `farm_twin/coach/stakeout_pdf.py`, `farm_twin/coach/consent.py`, `farm_twin/coach/offline_queue.py`, `farm_twin/coach/contracts.py`, `farm_twin/coach/README.md`, `tests/test_coach.py`, `tests/test_coach_deep.py`
- **Exact Next Step**: Integrate consent and offline queue with durable application services; verify farmer PDF layout and display flows

### [W5-C] AGENTS: LangGraph supervisor + workers, tool catalogue, durable checkpointing, approval tokens
- **Tier**: T2 | **Status**: PARTIAL
- **Key Files**: `farm_twin/agents/tools/registry.py`, `farm_twin/agents/governance.py`, `farm_twin/agents/state.py`, `farm_twin/agents/gates.py`, `farm_twin/agents/eval_safety.py`, `farm_twin/agents/supervisor.py`, `farm_twin/agents/graph.py`, `farm_twin/agents/workers.py`, `farm_twin/agents/fake_llm.py`, `farm_twin/agents/evals.py`, `farm_twin/agents/plans.yaml`, `farm_twin/agents/README.md`, `tests/test_agents.py`, `tests/test_agents_deep.py`
- **Exact Next Step**: Wire PostgreSQL checkpoint and append-only audit persistence; complete service-specific workers, retries/timeouts and graph interrupt/resume integration tests

## Wave: WAVE_6

### [W6-A] MLOPS: Dataset versioning, feature store with leakage tests, model registry, feedback loop T1-T18
- **Tier**: T3 | **Status**: PARTIAL
- **Key Files**: `farm_twin/mlops/datasets.py`, `farm_twin/mlops/feature_store.py`, `farm_twin/mlops/registry.py`, `farm_twin/mlops/feedback.py`, `farm_twin/mlops/conformal.py`, `farm_twin/mlops/pipelines.py`, `farm_twin/mlops/README.md`, `tests/test_mlops.py`
- **Exact Next Step**: Persist registry/feedback, finish production pipeline training and metadata wiring, and add calibration pipeline integration tests

### [W6-B] VISION: Permissive backbone point-supervised density-map counting, photo protocol, experimental design
- **Tier**: T3 | **Status**: PARTIAL
- **Key Files**: `farm_twin/ml/counting.py`, `farm_twin/ml/photo_protocol.py`, `farm_twin/ml/splits.py`, `farm_twin/ml/metrics.py`, `farm_twin/ml/canopy.py`, `farm_twin/ml/design_power.py`, `farm_twin/ml/README.md`, `tests/test_ml.py`
- **Exact Next Step**: Supply a reviewed permissive backbone and weights before training; add field photo datasets and measure count error on held-out fields/dates

### [W6-C] VALIDATION: Pilot protocol, immutable pre-registered predictions, skill vs baselines
- **Tier**: T3 | **Status**: PARTIAL
- **Key Files**: `experiments/pilot_protocol.py`, `experiments/README.md`, `tests/test_pilot_protocol.py`
- **Exact Next Step**: Collect and link real evidence from at least two seasons; agronomist reviews criteria before any validated status changes

### [W6-D] HARDENING: Profiling, load testing, security review, privacy consent/delete, runbooks
- **Tier**: T3 | **Status**: PARTIAL
- **Key Files**: `docs/SECURITY_CHECKLIST.md`, `docs/PRIVACY.md`, `docs/runbooks/incident-response.md`, `docs/runbooks/rollback-model.md`, `docs/runbooks/rotate-secrets.md`, `docs/runbooks/deploy.md`, `docs/runbooks/restore.md`, `scripts/backup_restore.ps1`, `scripts/backup_restore.sh`, `tools/make_sbom.py`, `tools/licence_audit.py`, `tools/load_test_api.py`, `tools/gen_release_notes.py`, `tests/test_hardening.py`
- **Exact Next Step**: Implement durable consent/export/delete and retention after product policy and storage contracts are defined; replace process-local limiter/audit controls before production deployment

## Wave: FINAL

### [FINAL-HALO] FINAL: HALO Integration Checklist & Verification (RESULT_INTEGRATION.md)
- **Tier**: T1 | **Status**: PARTIAL
- **Key Files**: `RESULT_INTEGRATION.md`, `tests/test_halo_integration.py`, `farm_twin/halo/IMPLEMENTATION_CHECKLIST.md`
- **Exact Next Step**: Developer implements HALO milestones M0-M7 and supplies simulator, field observations, posterior diagnostics and validation evidence
