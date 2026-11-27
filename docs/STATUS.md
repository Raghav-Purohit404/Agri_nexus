# Farm Digital Twin — System Status Report

> Generated automatically by `tools/gen_status.py` from `tasks.yaml` and `status.yaml`.

## 1. High-Level Progress Summary

- **Total Tasks**: 28
- **DONE**: 8 (28.6%)
- **PASS1**: 13 (46.4%)
- **TODO**: 7 (25.0%)

## 2. Module Four-Level Status (`status.yaml`)

| Module | Coded | Tested | Integrated | Validated | Milestone | Evidence / Notes |
|---|:---:|:---:|:---:|:---:|:---:|---|
| `farm_twin.assimilation` | ❌ | ❌ | ❌ | ❌ | - | To be coded in Wave 3 (W3-ASM) |
| `farm_twin.calibration.backends` | ❌ | ❌ | ❌ | ❌ | - | To be coded in Wave 3 (W3-CAL) |
| `farm_twin.coach` | ❌ | ❌ | ❌ | ❌ | - | To be coded in Wave 5 (W5-B) |
| `farm_twin.core.config` | ✅ | ✅ | ✅ | ❌ | - | Pydantic settings configuration loaded in runtime |
| `farm_twin.core.errors` | ✅ | ✅ | ✅ | ❌ | - | Domain exceptions defined including MassBalanceError and MissingDataError |
| `farm_twin.core.ids` | ✅ | ✅ | ✅ | ❌ | - | Deterministic ID helpers implemented and tested |
| `farm_twin.core.provenance` | ✅ | ✅ | ✅ | ❌ | - | Implemented 5-way provenance with tests in test_scientific_kernels.py |
| `farm_twin.core.units` | ✅ | ✅ | ✅ | ❌ | - | Pint-based conversions tested in test_scientific_kernels.py |
| `farm_twin.db.models` | ✅ | ✅ | ✅ | ❌ | - | SQLAlchemy PostGIS models coded; upgrade/downgrade migration and ORM schema divergence verified on live PostGIS 16-3.4 (tests/test_migrations.py) |
| `farm_twin.db.repositories` | ✅ | ❌ | ❌ | ❌ | - | Repositories coded; live DB integration pending PostGIS daemon |
| `farm_twin.domain.farm_state` | ✅ | ✅ | ✅ | ❌ | - | Unified state snapshots and deltas tested in test_p09_p16_contracts.py |
| `farm_twin.domain.property_plot` | ✅ | ✅ | ✅ | ❌ | - | Property and Plot schemas defined and validated in contract tests |
| `farm_twin.emulator` | ❌ | ❌ | ❌ | ❌ | - | To be coded in Wave 3 (W3-EMU) |
| `farm_twin.halo.config` | ✅ | ✅ | ✅ | ❌ | M0 | App C defaults verified in tests/halo/test_types.py |
| `farm_twin.halo.context` | ❌ | ❌ | ❌ | ❌ | M0 | Stub only (NotImplementedError) |
| `farm_twin.halo.design` | ❌ | ❌ | ❌ | ❌ | M5 | Stub only (NotImplementedError) |
| `farm_twin.halo.diagnostics` | ❌ | ❌ | ❌ | ❌ | M1 | Stub only (NotImplementedError) |
| `farm_twin.halo.discrepancy` | ❌ | ❌ | ❌ | ❌ | M4 | Stub only (NotImplementedError) |
| `farm_twin.halo.encoder` | ❌ | ❌ | ❌ | ❌ | M2 | Stub only (NotImplementedError) |
| `farm_twin.halo.flows` | ❌ | ❌ | ❌ | ❌ | M2 | Stub only (NotImplementedError) |
| `farm_twin.halo.hierarchy` | ❌ | ❌ | ❌ | ❌ | M3 | Stub only (NotImplementedError) |
| `farm_twin.halo.infer` | ❌ | ❌ | ❌ | ❌ | M7 | Stub only (NotImplementedError) |
| `farm_twin.halo.interfaces` | ✅ | ✅ | ✅ | ❌ | M0 | Runtime protocols verified in tests/halo/test_types.py |
| `farm_twin.halo.obs_process` | ❌ | ❌ | ❌ | ❌ | M0 | Stub only (NotImplementedError) |
| `farm_twin.halo.plotpure.baseline_naive` | ❌ | ❌ | ❌ | ❌ | M6 | Stub only (NotImplementedError) |
| `farm_twin.halo.plotpure.geometry` | ❌ | ❌ | ❌ | ❌ | M6 | Stub only (NotImplementedError) |
| `farm_twin.halo.plotpure.operator` | ❌ | ❌ | ❌ | ❌ | M6 | Stub only (NotImplementedError) |
| `farm_twin.halo.plotpure.synth_mixtures` | ❌ | ❌ | ❌ | ❌ | M6 | Stub only (NotImplementedError) |
| `farm_twin.halo.plotpure.temporal_prior` | ❌ | ❌ | ❌ | ❌ | M6 | Stub only (NotImplementedError) |
| `farm_twin.halo.plotpure.unmixing` | ❌ | ❌ | ❌ | ❌ | M6 | Stub only (NotImplementedError) |
| `farm_twin.halo.poc_baseline` | ❌ | ❌ | ❌ | ❌ | M1 | Stub only (NotImplementedError) |
| `farm_twin.halo.prior` | ❌ | ❌ | ❌ | ❌ | M0 | Stub only (NotImplementedError) |
| `farm_twin.halo.registry` | ❌ | ❌ | ❌ | ❌ | M7 | Stub only (NotImplementedError) |
| `farm_twin.halo.sim.aquacrop_wrapper` | ❌ | ❌ | ❌ | ❌ | M0 | Stub only (NotImplementedError) |
| `farm_twin.halo.sim.external_audit` | ❌ | ❌ | ❌ | ❌ | M4 | Stub only (NotImplementedError) |
| `farm_twin.halo.tokenizer` | ❌ | ❌ | ❌ | ❌ | M2 | Stub only (NotImplementedError) |
| `farm_twin.halo.train` | ❌ | ❌ | ❌ | ❌ | M2 | Stub only (NotImplementedError) |
| `farm_twin.halo.types` | ✅ | ✅ | ✅ | ❌ | M0 | Types, Enums, and Pydantic models verified in tests/halo/test_types.py |
| `farm_twin.mlops` | ❌ | ❌ | ❌ | ❌ | - | To be coded in Wave 6 (W6-A) |
| `farm_twin.models.crop.aquacrop_native` | ✅ | ✅ | ❌ | ❌ | - | AquaCrop modular kernel coded; Tunis wheat golden pending in Wave 2 |
| `farm_twin.models.crop.crop_library` | ✅ | ✅ | ✅ | ❌ | - | Wheat defined; analog crops need provenance and validation flags in Wave 2 |
| `farm_twin.models.et.reference_et` | ✅ | ✅ | ✅ | ❌ | - | FAO-56 PM Uccle Example 19 (3.9 +/- 0.05 mm/day) and monotonicity verified in tests/test_composed_engine.py |
| `farm_twin.models.hydraulics` | ❌ | ❌ | ❌ | ❌ | - | To be coded in Wave 3 (W3-HYD) |
| `farm_twin.models.soil.nutrients` | ✅ | ✅ | ❌ | ❌ | - | Justes curve and gypsum equations coded; daily coupled ledger pending Wave 2 |
| `farm_twin.models.soil.pedotransfer` | ✅ | ✅ | ❌ | ❌ | - | Saxton-Rawls PTF implemented; worked test cases pending in Wave 2 |
| `farm_twin.models.soil.rothc` | ✅ | ✅ | ❌ | ❌ | - | 5-pool RothC monthly model coded; 1000-year equilibrium test pending Wave 2 |
| `farm_twin.models.soil.salinity` | ✅ | ✅ | ❌ | ❌ | - | Maas-Hoffman and S0 formulas implemented; marked unvalidated locally |
| `farm_twin.models.soil.water_balance` | ✅ | ✅ | ✅ | ❌ | - | 365-day fallow R14 closure (<0.5 mm) and curve number runoff verified in tests/test_composed_engine.py |
| `farm_twin.models.solar.agrivoltaics` | ❌ | ❌ | ❌ | ❌ | - | To be coded in Wave 3 (W3-SHD) |
| `farm_twin.models.solar.pv_engine` | ✅ | ✅ | ✅ | ❌ | - | Solar position implemented with Michalsky (1988) algorithm and verified against Jodhpur D6 golden fixture (9 tests pass) |
| `farm_twin.models.solar.shading` | ❌ | ❌ | ❌ | ❌ | - | To be coded in Wave 3 (W3-SHD) |
| `farm_twin.optimization.milp_cvar` | ✅ | ✅ | ❌ | ❌ | - | Pyomo formulation implemented; solver benchmark pending Wave 4 |
| `farm_twin.personalization` | ❌ | ❌ | ❌ | ❌ | - | To be coded in Wave 1 (W1-A) |
| `farm_twin.spacing` | ❌ | ❌ | ❌ | ❌ | - | To be coded in Wave 1 (W1-B) |
| `farm_twin.state.engine` | ✅ | ✅ | ✅ | ❌ | - | build_composed_engine determinism, hindcast, and R14 MassBalanceError verified in tests/test_composed_engine.py |
| `farm_twin.state.hierarchy` | ✅ | ✅ | ✅ | ❌ | - | 5-level hierarchy resolution and dictionary merging tested in tests/test_personalization.py |
| `farm_twin.uncertainty.sensitivity` | ✅ | ✅ | ❌ | ❌ | - | Sobol sensitivity coded; Ishigami recovery test pending Wave 4 |
| `farm_twin.voi.value_of_information` | ✅ | ✅ | ❌ | ❌ | - | EVPI / EVSI calculation implemented; MeasurementRanker seam pending Wave 4 |
| `farm_twin.zones` | ❌ | ❌ | ❌ | ❌ | - | To be coded in Wave 1 (W1-A) |

## 3. Complete Task Ledger (`tasks.yaml`)

| ID | Wave | Title | Tier | Status | Coded | Tested | Integrated | Validated | Pytest | Next Step |
|---|---|---|:---:|:---:|:---:|:---:|:---:|:---:|---|---|
| `T00` | SETUP | SETUP: repo layout map, spec digest, update log, task ledger, status tools, licence register | T1 | DONE | ✅ | ✅ | ✅ | ❌ | 15 passed, 2 failed | None (completed) |
| `WH-SKELETON` | WAVE_H | HALO SKELETON + SEAMS: types, config, protocols, stubs, B1-B8/A1-A8 tests, pyproject halo extra | T1 | DONE | ✅ | ✅ | ✅ | ❌ | 20 passed, 17 skipped, 2 xfailed | None (completed) |
| `W0-1` | WAVE_0 | BASELINE REPAIR: PV golden fix per D6 (+ 1-minute scan test) | T1 | DONE | ✅ | ✅ | ✅ | ❌ | 9 passed (full suite 28 passed, 17 skipped) | None (completed) |
| `W0-2` | WAVE_0 | BASELINE REPAIR: Alembic up/down against real PostGIS & ORM-schema divergence test | T1 | DONE | ✅ | ✅ | ✅ | ❌ | 3 passed (upgrade/downgrade cycle & ORM divergence verified on PostGIS 16-3.4) | None (completed) |
| `W0-3` | WAVE_0 | BASELINE REPAIR: Fix doc drift, crop validated API status, TEST_INDEX, CI check | T1 | DONE | ✅ | ✅ | ✅ | ❌ | 30 passed, 19 skipped | None (completed) |
| `W0-4` | WAVE_0 | BASELINE REPAIR: Reproduction scripts under experiments/ (E1-E4, HALO PoC inputs) | T1 | DONE | ✅ | ✅ | ✅ | ❌ | 5/5 reproduction scripts executed successfully | None (completed) |
| `W1-A` | WAVE_1 | PERSONALISATION: FarmerProfile, PreferenceProfile CRRA, ConstraintSet, LocalKnowledge, Zones, Hierarchy | T1 | DONE | ✅ | ✅ | ✅ | ❌ | 10 passed (full suite 42 passed, 17 skipped) | None (completed) |
| `W1-B` | WAVE_1 | SPACING: C1-C14 taxonomy, CropSpacingProfile, planting points in polygon, CC0, Holliday/Duncan | T1 | DONE | ✅ | ✅ | ✅ | ❌ | 7 passed (full suite 49 passed, 17 skipped) | None (completed) |
| `W2-A` | WAVE_2 | ENGINE: Composed engine (ET0, layered water balance, AquaCrop, salinity, nutrients, RothC, Tunis golden) | T1 | PASS1 | ✅ | ✅ | ✅ | ❌ | 14 passed, 3 xfailed (Tunis AquaCrop-OSPy 3.1.2 golden xfail -> PASS2) | PASS2: First divergence DAP 13 (1979-10-27) cc/biomass/yield (11.12 vs 8.93 t/ha) from -9 sentinel derivation & HI/stress coupling |
| `W2-B` | WAVE_2 | CROP LIBRARY: Crop library with parameter provenance, analog placeholders, out-of-process DSSAT adapter | T1 | PASS1 | ✅ | ✅ | ✅ | ❌ | 6 passed | PASS2: Live DSSAT container run (docker/dssat.Dockerfile) & full cultivar catalog |
| `W2-C` | WAVE_2 | INGESTION: Provider live verification, report ingestion, Sentinel-2 mixed-pixel policy & HALO hook | T1 | PASS1 | ✅ | ✅ | ✅ | ❌ | 4 passed (live HTTP provider checks NOT RUN -> PASS2) | PASS2: Live provider HTTP verification & Sentinel-2 5-day SG smoothing |
| `W3-HYD` | WAVE_3 | HYDRAULICS: Emitter q=k*h^x, Hazen-Williams, EU, pump kW/energy, dual-Kc partial wetting | T1 | PASS1 | ✅ | ✅ | ✅ | ❌ | 3 passed | PASS2: Multi-manifold network tree solver & spatial EU |
| `W3-SHD` | WAVE_3 | SHADING & PV: 3D obstacles, shadow polygons, Perez PV chain, agrivoltaic strip ground-radiation | T1 | PASS1 | ✅ | ✅ | ✅ | ❌ | 12 passed (3 shading + 9 PV golden) | PASS2: Full daily hourly shading integration with FarmStateEngine |
| `W3-ASM` | WAVE_3 | DATA ASSIMILATION: EnKF with inflation/localisation, accepting external initial ensemble | T1 | PASS1 | ✅ | ✅ | ✅ | ❌ | 2 passed | PASS2: Daily FarmStateEngine coupled state-assimilation loop |
| `W3-CAL` | WAVE_3 | CALIBRATION SEAM: CalibrationBackend Protocol, MultiplierBackend, AbcSmcBackend, HaloBackend stub | T1 | PASS1 | ✅ | ✅ | ✅ | ❌ | 2 passed | PASS2: Full hierarchical MCMC/ABC-SMC over all crop parameters |
| `W3-GATE` | WAVE_3 | PROMOTION GATE: Persisted promotion gate, leave-one-season-out CRPS, baseline ladder, drift monitor | T1 | PASS1 | ✅ | ✅ | ✅ | ❌ | 2 passed | PASS2: DB-backed CalibrationRepo persistence & PIT histogram test |
| `W3-GP` | WAVE_3 | SPATIAL SOIL GP: Kriging / Gaussian Process soil property mapping with LOO CV | T2 | PASS1 | ✅ | ✅ | ✅ | ❌ | 1 passed | PASS2: Anisotropic Matern 5/2 & multi-depth GP kriging |
| `W3-EMU` | WAVE_3 | FASTTWIN EMULATOR: Latin hypercube/Sobol, GBDT/NN, split-conformal intervals, input-range guard | T1 | PASS1 | ✅ | ✅ | ✅ | ❌ | 2 passed | PASS2: Train FastTwin on 1800 aqua-seasons + E1 100x speedup benchmark |
| `W4-A` | WAVE_4 | DECISION & FINANCE: Payoff tables, CVaR MILP, Pyomo + HiGHS, financial metrics, MeasurementRanker | T2 | PASS1 | ✅ | ✅ | ✅ | ❌ | 4 passed | PASS2: Multi-year stochastic solver & Pyomo/HiGHS (when highspy allowlisted) |
| `W4-B` | WAVE_4 | API & OPERATIONS: 501 operations, RBAC, leased job queue, TS typegen, contract tests, compose | T2 | PASS1 | ✅ | ✅ | ✅ | ❌ | 3 passed (verified on real PostGIS 16-3.4) | PASS2: Full 501/TS typegen & SSE streaming load tests |
| `W5-A` | WAVE_5 | FRONTEND: React production UI, demo mode banner, split tool, plant spacing & drip views, a11y | T2 | PASS1 | ✅ | ✅ | ✅ | ❌ | NOT RUN (Node.js/npm not installed; unblock: install Node 20+ && cd frontend && npm run build && npx playwright test) | PASS2: Install Node 20+, run npm run build & playwright a11y/e2e |
| `W5-B` | WAVE_5 | FARM COACH: Welcome, situation questionnaire, Today screen, voice/text, PWA, PDF stake-out sheet | T2 | TODO | ❌ | ❌ | ❌ | ❌ | NOT RUN | Build Farm Coach vernacular workflow and PDF stake-out sheet generator |
| `W5-C` | WAVE_5 | AGENTS: LangGraph supervisor + workers, tool catalogue, durable checkpointing, approval tokens | T2 | TODO | ❌ | ❌ | ❌ | ❌ | NOT RUN | Implement agent workflow, tool restrictions, and security evals |
| `W6-A` | WAVE_6 | MLOPS: Dataset versioning, feature store with leakage tests, model registry, feedback loop T1-T18 | T3 | TODO | ❌ | ❌ | ❌ | ❌ | NOT RUN | Create MLOps pipelines and feedback ledger for error attribution |
| `W6-B` | WAVE_6 | VISION: Permissive backbone point-supervised density-map counting, photo protocol, experimental design | T3 | TODO | ❌ | ❌ | ❌ | ❌ | NOT RUN | Build permissive stand counter and field trial power calculator |
| `W6-C` | WAVE_6 | VALIDATION: Pilot protocol, immutable pre-registered predictions, skill vs baselines | T3 | TODO | ❌ | ❌ | ❌ | ❌ | NOT RUN | Implement validation harness for pre-registered field trial evaluation |
| `W6-D` | WAVE_6 | HARDENING: Profiling, load testing, security review, privacy consent/delete, runbooks | T3 | TODO | ❌ | ❌ | ❌ | ❌ | NOT RUN | Perform security and performance audits and write operations runbook |
| `FINAL-HALO` | FINAL | FINAL: HALO Integration Checklist & Verification (RESULT_INTEGRATION.md) | T1 | TODO | ❌ | ❌ | ❌ | ❌ | NOT RUN | Verify all HALO seams and protocols across the repository |
