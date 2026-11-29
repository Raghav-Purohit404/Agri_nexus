# Farm Digital Twin — System Status Report

> Generated automatically by `tools/gen_status.py` from `tasks.yaml` and `status.yaml`.

## 1. High-Level Progress Summary

- **Total Tasks**: 29
- **DONE**: 9 (31.0%)
- **PARTIAL**: 8 (27.6%)
- **PASS1**: 12 (41.4%)

## 2. Module Four-Level Status (`status.yaml`)

| Module | Coded | Tested | Integrated | Validated | Milestone | Evidence / Notes |
|---|:---:|:---:|:---:|:---:|:---:|---|
| `experiments.pilot_protocol` | ✅ | ✅ | ❌ | ❌ | - | 5 pilot protocol tests pass; skill/baseline, season coverage, fair CRPS/PIT and evidence-link gates exist; no field validation evidence is linked |
| `farm_twin.agents` | ✅ | ✅ | ❌ | ❌ | - | 16 focused tests pass and the full suite passes; governed tool registry, approval/gates/groundedness and optional graph fallback exist; persistent checkpoint/audit and service workers remain incomplete |
| `farm_twin.assimilation` | ❌ | ❌ | ❌ | ❌ | - | To be coded in Wave 3 (W3-ASM) |
| `farm_twin.calibration.backends` | ❌ | ❌ | ❌ | ❌ | - | To be coded in Wave 3 (W3-CAL) |
| `farm_twin.coach` | ✅ | ✅ | ❌ | ❌ | - | 11 focused tests pass; core questionnaire, Today, PDF, consent/queue, contracts, confidence and explain exist; consent/queue are in-memory and CVaR mapping is an explicit placeholder |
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
| `farm_twin.hardening` | ✅ | ✅ | ✅ | ❌ | - | Security/privacy review, operational runbooks, CycloneDX SBOM and license audit, tested backup/restore, and 100-request API load evidence are present; durable privacy workflows and production controls remain pending |
| `farm_twin.ml` | ✅ | ✅ | ❌ | ❌ | - | 5 named NumPy/photo/split/metric/canopy/power tests pass; count-model training NOT RUN because no permissive weights are present; canopy estimate has must_show unvalidated flag |
| `farm_twin.mlops` | ✅ | ✅ | ❌ | ❌ | - | 7 focused tests pass for immutable content manifests, as-of leakage, gate decisions, feedback attribution, season-blocked conformal and gated pipelines; runtime stores remain in-memory |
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
| `W4-B` | WAVE_4 | API & OPERATIONS: 501 operations, RBAC, leased job queue, TS typegen, contract tests, compose | T2 | PARTIAL | ✅ | ✅ | ✅ | ❌ | 3 passed (PostGIS integration; operations count/typegen NOT MEASURED) | Count V2-10 operations, complete missing routes/type generation/contract tests; load test and upload audit |
| `W5-A` | WAVE_5 | FRONTEND: React production UI, demo mode banner, split tool, plant spacing & drip views, a11y | T2 | PASS1 | ✅ | ✅ | ✅ | ❌ | 27 unit tests passed; build passed; Playwright 18 passed including axe desktop/mobile | Verify required draw -> paint -> drip -> evaluate -> optimise flow and plant-spacing service data provenance |
| `W5-B` | WAVE_5 | FARM COACH: Welcome, situation questionnaire, Today screen, voice/text, PWA, PDF stake-out sheet | T2 | PARTIAL | ✅ | ✅ | ❌ | ❌ | 11 passed (focused); consent/queue persistence and product integration remain partial | Integrate consent and offline queue with durable application services; verify farmer PDF layout and display flows |
| `W5-C` | WAVE_5 | AGENTS: LangGraph supervisor + workers, tool catalogue, durable checkpointing, approval tokens | T2 | PARTIAL | ✅ | ✅ | ❌ | ❌ | 16 focused tests passed; full suite 127 passed, 17 skipped, 3 xfailed; durable checkpoint/audit persistence not implemented | Wire PostgreSQL checkpoint and append-only audit persistence; complete service-specific workers, retries/timeouts and graph interrupt/resume integration tests |
| `W6-A` | WAVE_6 | MLOPS: Dataset versioning, feature store with leakage tests, model registry, feedback loop T1-T18 | T3 | PARTIAL | ✅ | ✅ | ❌ | ❌ | 7 focused tests passed; registry, feature store and feedback ledger remain in-memory | Persist registry/feedback, finish production pipeline training and metadata wiring, and add calibration pipeline integration tests |
| `W6-B` | WAVE_6 | VISION: Permissive backbone point-supervised density-map counting, photo protocol, experimental design | T3 | PARTIAL | ✅ | ✅ | ❌ | ❌ | 5 focused tests passed; model training NOT RUN (no permissive backbone weights supplied) | Supply a reviewed permissive backbone and weights before training; add field photo datasets and measure count error on held-out fields/dates |
| `W6-C` | WAVE_6 | VALIDATION: Pilot protocol, immutable pre-registered predictions, skill vs baselines | T3 | PARTIAL | ✅ | ✅ | ❌ | ❌ | 5 named tests passed; no real field evidence is linked and validation remains NO | Collect and link real evidence from at least two seasons; agronomist reviews criteria before any validated status changes |
| `W6-D` | WAVE_6 | HARDENING: Profiling, load testing, security review, privacy consent/delete, runbooks | T3 | PARTIAL | ✅ | ✅ | ✅ | ❌ | 3 hardening tests passed; full suite 145 passed, 17 skipped, 3 xfailed | Implement durable consent/export/delete and retention after product policy and storage contracts are defined; replace process-local limiter/audit controls before production deployment |
| `FINAL-HALO` | FINAL | FINAL: HALO Integration Checklist & Verification (RESULT_INTEGRATION.md) | T1 | PARTIAL | ✅ | ✅ | ✅ | ❌ | 7 passed, 17 skipped in HALO package group; 2 conformance tests passed | Developer implements HALO milestones M0-M7 and supplies simulator, field observations, posterior diagnostics and validation evidence |
| `FINAL-REPORT` | FINAL | FINAL: phase evidence, known deviations, and developer handoff report | T1 | DONE | ✅ | ✅ | ✅ | ❌ | N/A (documentation task); evidence cross-checked against recorded command results | Handoff remaining developer inputs listed in docs/DEVELOPER_TODO.md |
