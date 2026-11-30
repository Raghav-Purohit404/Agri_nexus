# Farm Digital Twin — Pending Tasks Ledger

> Generated automatically by `tools/gen_status.py` from `tasks.yaml`.
> Total Pending Tasks: 23 / 31

## Wave: WAVE_0

### [W0-4] BASELINE REPAIR: Reproduction scripts under experiments/ (E1-E4, HALO PoC inputs)
- **Tier**: T1 | **Status**: PARTIAL
- **Key Files**: `experiments/reproduce_e1_emulator.py`, `experiments/reproduce_e2_assimilation.py`, `experiments/reproduce_e3_hybrid_calibration.py`, `experiments/reproduce_e4_voi_sampling.py`, `experiments/reproduce_halo_poc_inputs.py`, `docs/RUNBOOK_RESUME.md`, `docs/DEVELOPER_TODO.md`, `RESULT_W0.md`
- **Exact Next Step**: Reproduce each experiment only when its specified version, immutable data, and economic inputs are available; do not substitute synthetic outcomes or alter D1 gates.

## Wave: WAVE_2

### [W2-A] ENGINE: Composed engine (ET0, layered water balance, AquaCrop, salinity, nutrients, RothC, Tunis golden)
- **Tier**: T1 | **Status**: PASS1
- **Key Files**: `farm_twin/state/engine.py`, `farm_twin/models/et/reference_et.py`, `farm_twin/models/soil/water_balance.py`, `farm_twin/models/crop/aquacrop_native.py`, `farm_twin/models/soil/salinity.py`, `farm_twin/models/soil/nutrients.py`, `farm_twin/models/soil/rothc.py`, `RESULT_W2A.md`
- **Exact Next Step**: Align stress-stage semantics from DAP 8 onward, then resolve CC divergence at DAP 112 and rerun all six seasonal yield and SMT70 goldens; performance and E1-E4 remain NOT RUN

### [W2-B] CROP LIBRARY: Crop library with parameter provenance, analog placeholders, out-of-process DSSAT adapter
- **Tier**: T1 | **Status**: PASS1
- **Key Files**: `farm_twin/models/crop/crop_library.py`, `farm_twin/models/crop/dssat_adapter.py`, `farm_twin/models/crop/README.md`
- **Exact Next Step**: DSSAT container NOT RUN: Docker is installed, but no DSSAT image or Dockerfile exists in this checkout; add a licensed, reproducible out-of-process container definition before running.

### [W2-C] INGESTION: Provider live verification, report ingestion, Sentinel-2 mixed-pixel policy & HALO hook
- **Tier**: T1 | **Status**: PARTIAL
- **Key Files**: `farm_twin/data/providers/weather_providers.py`, `farm_twin/data/providers/soil_providers.py`, `farm_twin/data/ingestion/soil_report.py`, `farm_twin/gis/sentinel.py`, `farm_twin/data/README.md`, `farm_twin/gis/README.md`
- **Exact Next Step**: Acquire Agmarknet API key/resource ID and IMD registered files; diagnose SoilGrids provider timeout; implement Sentinel-2 5-day Savitzky-Golay smoothing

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
- **Exact Next Step**: Couple daily assimilation to FarmStateEngine; external initial ensemble and deterministic scalar equality are verified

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
- **Key Files**: `farm_twin/emulator/fast_twin.py`, `farm_twin/emulator/README.md`, `experiments/benchmark_real_aquacrop_emulator.py`, `tests/test_real_aquacrop_emulator_benchmark.py`, `docs/benchmarks/real_aquacrop_fasttwin_50_181.json`, `docs/benchmarks/d1_real_aquacrop_fasttwin_50_181.json`
- **Exact Next Step**: Collect additional independent held-out seasons and define/recover the prior promoted parameter version before reevaluating D1 promotion; preserve the calibrated-multiplier production/default.

## Wave: WAVE_4

### [W4-A] DECISION & FINANCE: Payoff tables, CVaR MILP, Pyomo + HiGHS, financial metrics, MeasurementRanker
- **Tier**: T2 | **Status**: PASS1
- **Key Files**: `farm_twin/optimization/milp_cvar.py`, `farm_twin/models/finance/cashflow.py`, `farm_twin/voi/value_of_information.py`, `farm_twin/optimization/README.md`
- **Exact Next Step**: PASS2: Multi-year stochastic solver & Pyomo/HiGHS (when highspy allowlisted)

### [W4-B] API & OPERATIONS: 501 operations, RBAC, leased job queue, TS typegen, contract tests, compose
- **Tier**: T2 | **Status**: PARTIAL
- **Key Files**: `farm_twin/api/routers.py`, `farm_twin/api/jobs.py`, `farm_twin/api/service.py`, `farm_twin/api/README.md`, `farm_twin/db/repositories.py`
- **Exact Next Step**: Complete remaining V2-10 science adapters and strict response schemas; implement category-specific parsers, privacy deletion and upload retry/history acceptance

## Wave: WAVE_5

### [W5-A] FRONTEND: React production UI, demo mode banner, split tool, plant spacing & drip views, a11y
- **Tier**: T2 | **Status**: PASS1
- **Key Files**: `frontend/src/App.tsx`, `frontend/src/components/`, `frontend/README.md`
- **Exact Next Step**: Add touch-drawn freeform farm/plot boundaries with a valid spatial reference; complete onboarding edits and drafts, category parsers, upload retries and history; retain explicit NOT CONFIGURED state for optimization until measured payoff/capex inputs exist

### [W5-B] FARM COACH: Welcome, situation questionnaire, Today screen, voice/text, PWA, PDF stake-out sheet
- **Tier**: T2 | **Status**: PARTIAL
- **Key Files**: `farm_twin/coach/questionnaire.py`, `farm_twin/coach/today.py`, `farm_twin/coach/i18n.py`, `farm_twin/coach/explain.py`, `farm_twin/coach/confidence.py`, `farm_twin/coach/stakeout_pdf.py`, `farm_twin/coach/consent.py`, `farm_twin/coach/offline_queue.py`, `farm_twin/coach/contracts.py`, `farm_twin/coach/README.md`, `tests/test_coach.py`, `tests/test_coach_deep.py`
- **Exact Next Step**: Integrate consent and offline queue with durable application services; verify farmer PDF layout and display flows

### [W5-C] AGENTS: LangGraph supervisor + workers, tool catalogue, durable checkpointing, approval tokens
- **Tier**: T2 | **Status**: PARTIAL
- **Key Files**: `farm_twin/agents/tools/registry.py`, `farm_twin/agents/governance.py`, `farm_twin/agents/state.py`, `farm_twin/agents/gates.py`, `farm_twin/agents/eval_safety.py`, `farm_twin/agents/supervisor.py`, `farm_twin/agents/graph.py`, `farm_twin/agents/workers.py`, `farm_twin/agents/fake_llm.py`, `farm_twin/agents/evals.py`, `farm_twin/agents/plans.yaml`, `farm_twin/agents/README.md`, `tests/test_agents.py`, `tests/test_agents_deep.py`
- **Exact Next Step**: Adapt checkpoint repository to production graph checkpointer interface, persist approval token use/audit, and finish service-specific worker and interrupt/resume integration tests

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

### [TYPES] TYPES AND LINT: core mypy cleanup, CI ratchet, Ruff findings
- **Tier**: T2 | **Status**: PARTIAL
- **Key Files**: `tools/check_mypy_baseline.py`, `tests/test_mypy_baseline.py`, `.github/workflows/ci.yml`, `pyproject.toml`
- **Exact Next Step**: Reduce mypy diagnostics by module, beginning with core, domain, state, models, calibration, emulator, and api; preserve a non-increasing baseline.

### [COVERAGE] COVERAGE: raise whole-package branch and statement evidence toward 75 percent
- **Tier**: T2 | **Status**: PARTIAL
- **Key Files**: `tests/`, `tests/test_api_entrypoints.py`, `tests/test_engine_edge_branches.py`, `tests/test_mlops_deep.py`, `tests/test_promotion_gate.py`, `tests/test_runtime_services.py`
- **Exact Next Step**: Continue adding branch tests to low-coverage active packages toward 75 percent; do not count unimplemented HALO stubs as covered behavior.
