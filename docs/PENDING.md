# Farm Digital Twin — Pending Tasks Ledger

> Generated automatically by `tools/gen_status.py` from `tasks.yaml`.
> Total Pending Tasks: 27 / 34

## Wave: WAVE_0

### [W0-4] BASELINE REPAIR: Reproduction scripts under experiments/ (E1-E4, HALO PoC inputs)
- **Tier**: T1 | **Status**: PARTIAL
- **Key Files**: `experiments/reproduce_e1_emulator.py`, `experiments/reproduce_e2_assimilation.py`, `experiments/reproduce_e3_hybrid_calibration.py`, `experiments/reproduce_e4_voi_sampling.py`, `experiments/reproduce_halo_poc_inputs.py`, `docs/RUNBOOK_RESUME.md`, `docs/DEVELOPER_TODO.md`, `RESULT_W0.md`
- **Exact Next Step**: Add verified experiment-specific handlers and real inputs; synthetic fixtures validate schemas only. Current E1-E4 outputs must remain NOT RUN.

## Wave: WAVE_2

### [W2-A] ENGINE: Composed engine (ET0, layered water balance, AquaCrop, salinity, nutrients, RothC, Tunis golden)
- **Tier**: T1 | **Status**: PASS1
- **Key Files**: `farm_twin/state/engine.py`, `farm_twin/models/et/reference_et.py`, `farm_twin/models/soil/water_balance.py`, `farm_twin/models/crop/aquacrop_native.py`, `farm_twin/models/soil/salinity.py`, `farm_twin/models/soil/nutrients.py`, `farm_twin/models/soil/rothc.py`, `RESULT_W2A.md`
- **Exact Next Step**: Reference engine is the only default; native remains explicitly gated experimental. Field validation and performance acceptance remain open.

### [W2-B] CROP LIBRARY: Crop library with parameter provenance, analog placeholders, out-of-process DSSAT adapter
- **Tier**: T1 | **Status**: PASS1
- **Key Files**: `farm_twin/models/crop/crop_library.py`, `farm_twin/models/crop/dssat_adapter.py`, `farm_twin/models/crop/README.md`
- **Exact Next Step**: DSSAT container NOT RUN: no binary or licensed install is present. Exact command after provisioning: docker compose --profile dssat run --rm dssat_smoke; exit 77 means unavailable. Input formatting is not scientific validation.

### [W2-C] INGESTION: Provider live verification, report ingestion, Sentinel-2 mixed-pixel policy & HALO hook
- **Tier**: T1 | **Status**: PARTIAL
- **Key Files**: `farm_twin/data/providers/weather_providers.py`, `farm_twin/data/providers/soil_providers.py`, `farm_twin/data/ingestion/soil_report.py`, `farm_twin/gis/sentinel.py`, `farm_twin/data/README.md`, `farm_twin/gis/README.md`
- **Exact Next Step**: Complete direct operational verification when provider availability and credentials permit; obtain Agmarknet API key/resource id and registered IMD NetCDF files/variable mapping.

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
- **Key Files**: `farm_twin/emulator/fast_twin.py`, `farm_twin/emulator/README.md`, `experiments/benchmark_real_aquacrop_emulator.py`, `tests/test_real_aquacrop_emulator_benchmark.py`, `docs/benchmarks/real_aquacrop_fasttwin_50_181.json`, `docs/benchmarks/d1_real_aquacrop_fasttwin_50_181.json`, `docs/benchmarks/d1_year_blocked_aquacrop_fasttwin_20_181.json`
- **Exact Next Step**: Resolve interval calibration, physical sanity and input-range failures; recover prior promoted parameter version; only then rerun promotion gate.

## Wave: WAVE_4

### [W4-A] DECISION & FINANCE: Payoff tables, CVaR MILP, Pyomo + HiGHS, financial metrics, MeasurementRanker
- **Tier**: T2 | **Status**: PASS1
- **Key Files**: `farm_twin/optimization/milp_cvar.py`, `farm_twin/models/finance/cashflow.py`, `farm_twin/voi/value_of_information.py`, `farm_twin/optimization/README.md`
- **Exact Next Step**: PASS2: Multi-year stochastic solver & Pyomo/HiGHS (when highspy allowlisted)

### [W4-B] API & OPERATIONS: 501 operations, RBAC, leased job queue, TS typegen, contract tests, compose
- **Tier**: T2 | **Status**: PARTIAL
- **Key Files**: `farm_twin/api/routers.py`, `farm_twin/api/jobs.py`, `farm_twin/api/service.py`, `farm_twin/api/README.md`, `farm_twin/db/repositories.py`
- **Exact Next Step**: Complete remaining V2-10 science adapters and response schemas; production authentication/provider configuration and full contract coverage remain open

## Wave: WAVE_5

### [W5-A] FRONTEND: React production UI, demo mode banner, split tool, plant spacing & drip views, a11y
- **Tier**: T2 | **Status**: PASS1
- **Key Files**: `frontend/src/App.tsx`, `frontend/src/components/`, `frontend/src/api/offlineQueue.ts`, `frontend/src/i18n.ts`, `frontend/tests/unit/api/offlineQueue.test.ts`, `frontend/tests/unit/i18n.test.ts`, `frontend/README.md`
- **Exact Next Step**: Translate remaining App/FarmSetup/document workflow strings to Hindi; finish upload retry/history and field usability evidence. Optimizer stays NOT CONFIGURED without measured payoff/capex inputs.

### [W5-B] FARM COACH: Welcome, situation questionnaire, Today screen, voice/text, PWA, PDF stake-out sheet
- **Tier**: T2 | **Status**: PARTIAL
- **Key Files**: `farm_twin/coach/questionnaire.py`, `farm_twin/coach/today.py`, `farm_twin/coach/i18n.py`, `farm_twin/coach/explain.py`, `farm_twin/coach/confidence.py`, `farm_twin/coach/stakeout_pdf.py`, `farm_twin/coach/consent.py`, `farm_twin/coach/offline_queue.py`, `farm_twin/coach/contracts.py`, `farm_twin/coach/README.md`, `tests/test_coach.py`, `tests/test_coach_deep.py`
- **Exact Next Step**: Integrate consent and offline queue with durable application services; verify farmer PDF layout and display flows

### [W5-C] AGENTS: LangGraph supervisor + workers, tool catalogue, durable checkpointing, approval tokens
- **Tier**: T2 | **Status**: PARTIAL
- **Key Files**: `farm_twin/agents/tools/registry.py`, `farm_twin/agents/governance.py`, `farm_twin/agents/state.py`, `farm_twin/agents/gates.py`, `farm_twin/agents/eval_safety.py`, `farm_twin/agents/supervisor.py`, `farm_twin/agents/graph.py`, `farm_twin/agents/workers.py`, `farm_twin/agents/fake_llm.py`, `farm_twin/agents/evals.py`, `farm_twin/agents/plans.yaml`, `farm_twin/agents/README.md`, `tests/test_agents.py`, `tests/test_agents_deep.py`, `tests/test_agent_checkpoint_restart.py`
- **Exact Next Step**: Wire a graph-native persistent checkpointer and durable approval-token use/audit; restart test currently verifies raw PostgreSQL checkpoint row round-trip, not graph continuation. Production model groundedness/injection validation remains NOT RUN with FakeLLM only.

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
- **Key Files**: `docs/SECURITY_CHECKLIST.md`, `docs/PRIVACY.md`, `docs/runbooks/incident-response.md`, `docs/runbooks/rollback-model.md`, `docs/runbooks/rotate-secrets.md`, `docs/runbooks/deploy.md`, `docs/runbooks/restore.md`, `scripts/backup_restore.ps1`, `scripts/backup_restore.sh`, `tools/make_sbom.py`, `tools/licence_audit.py`, `tools/load_test_api.py`, `tools/gen_release_notes.py`, `tests/test_hardening.py`, `tests/test_load_test_api.py`, `tests/test_security_controls.py`, `tests/test_secrets_scan.py`, `tests/test_sbom.py`, `tools/secrets_scan.py`, `docs/sbom.cdx.json`
- **Exact Next Step**: Install/run an approved vulnerability scanner, provision operational malware scanning and retention policy, and complete threat-model and production recovery review. Current upload path fails closed without scanner.

## Wave: FINAL

### [FINAL-HALO] FINAL: HALO Integration Checklist & Verification (RESULT_INTEGRATION.md)
- **Tier**: T1 | **Status**: PARTIAL
- **Key Files**: `RESULT_INTEGRATION.md`, `tests/test_halo_integration.py`, `farm_twin/halo/IMPLEMENTATION_CHECKLIST.md`
- **Exact Next Step**: Developer implements HALO milestones M0-M7 and supplies simulator, field observations, posterior diagnostics and validation evidence

### [TYPES] TYPES AND LINT: core mypy cleanup, CI ratchet, Ruff findings
- **Tier**: T2 | **Status**: PARTIAL
- **Key Files**: `tools/check_mypy_baseline.py`, `tests/test_mypy_baseline.py`, `.github/workflows/ci.yml`, `pyproject.toml`
- **Exact Next Step**: Reduce state/models/calibration/emulator/api/mlops/agents diagnostics batch by batch, lowering CI ceilings only after a measured Docker pass.

### [COVERAGE] COVERAGE: raise whole-package branch and statement evidence toward 75 percent
- **Tier**: T2 | **Status**: PARTIAL
- **Key Files**: `tests/`, `tests/test_api_entrypoints.py`, `tests/test_engine_edge_branches.py`, `tests/test_mlops_deep.py`, `tests/test_promotion_gate.py`, `tests/test_runtime_services.py`, `tests/test_edition_coverage_foundations.py`
- **Exact Next Step**: Continue meaningful tests for active low-coverage API, repository, agrivoltaic and PV behavior; whole-package coverage is 70%, below 75%.

### [FINAL-REPORT] FINAL: phase evidence, known deviations, and developer handoff report
- **Tier**: T1 | **Status**: PARTIAL
- **Key Files**: `FINAL_REPORT.md`, `docs/DEVELOPER_TODO.md`
- **Exact Next Step**: Review blockers in docs/PENDING.md, then begin P09; retain developer-owned HALO boundary.

### [PERFORMANCE] Edition 1 scenario runtime benchmarks
- **Tier**: T2 | **Status**: PARTIAL
- **Key Files**: `experiments/benchmark_edition1_performance.py`, `docs/benchmarks/edition1_performance.json`
- **Exact Next Step**: Implement an explicit vectorized/batched scenario runner and obtain a legitimate ten-year forcing dataset; profile reference and any explicitly non-promoted emulator separately.

### [HALO-SEAMS] Non-HALO observation, uncertainty and resumable simulation seams
- **Tier**: T2 | **Status**: PARTIAL
- **Key Files**: `farm_twin/db/repositories.py`, `farm_twin/models/crop/engine.py`, `farm_twin/calibration/prior_range_job.py`, `farm_twin/gis/sentinel.py`, `farm_twin/assimilation/enkf.py`, `docs/HALO_READINESS.md`, `docs/benchmarks/prior_range_orchestration_smoke.json`
- **Exact Next Step**: Supply accepted posterior/prior draws and ten-year weather; do not promote emulator until D1 gates pass; HALO owner implements internals.

## Wave: NON_HALO

### [N01] Non-HALO study execution, evidence boundaries and research safeguards
- **Tier**: T2 | **Status**: PASS1
- **Key Files**: `farm_twin/research/worker.py`, `farm_twin/db/research_permissions.py`, `farm_twin/research/water_replay.py`, `farm_twin/research/fpo_milp.py`, `farm_twin/ml/residual.py`
- **Exact Next Step**: Supply independent field data and provision production roles. Native wheat reference checks pass; field validation remains open.
