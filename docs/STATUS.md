# Farm Digital Twin — System Status Report

> Generated automatically by `tools/gen_status.py` from `tasks.yaml` and `status.yaml`.

## 1. High-Level Progress Summary

- **Total Tasks**: 34
- **DONE**: 7 (20.6%)
- **PARTIAL**: 15 (44.1%)
- **PASS1**: 12 (35.3%)

## 2. Module Four-Level Status (`status.yaml`)

| Module | Coded | Tested | Integrated | Validated | Milestone | Evidence / Notes |
|---|:---:|:---:|:---:|:---:|:---:|---|
| `experiments.pilot_protocol` | ✅ | ✅ | ❌ | ❌ | - | 5 pilot protocol tests pass; skill/baseline, season coverage, fair CRPS/PIT and evidence-link gates exist; no field validation evidence is linked |
| `farm_twin.agents` | ✅ | ✅ | ❌ | ❌ | - | Agent safety release eval passes groundedness 50/50 and prohibitions 4/4; Postgres checkpoint event survives session restart, but graph-native checkpoint/audit and service worker integration remain incomplete. |
| `farm_twin.api` | ✅ | ✅ | ✅ | ❌ | - | Real PostGIS runtime serves authenticated properties, plot detail, 11 added V2-10 operations, queued jobs, Coach Today, Fake LLM SSE checkpoints, human approval, and atomic categorized document batches across 12 categories; 8 API/schema checks pass; category parsers and full API acceptance remain incomplete. |
| `farm_twin.api.privacy_controls` | ✅ | ✅ | ✅ | ❌ | - | PostgreSQL-backed shared limiter, append-only audit and consent/export/delete routes exercised against PostGIS; no external security audit claimed. |
| `farm_twin.assimilation` | ✅ | ✅ | ✅ | ❌ | - | EnKF tests include seeded exact scalar Kalman equality; coupled daily FarmState assimilation is not implemented. |
| `farm_twin.calibration.backends` | ✅ | ✅ | ✅ | ❌ | - | Backend, conjugate f_hat, identifiability and plot-level sample/contraction checks pass; HALO remains a stub fallback. |
| `farm_twin.calibration.prior_range_job` | ✅ | ✅ | ✅ | ❌ | - | 10,000 synthetic callback rows resumed with hash-verified checkpoints and 0.80 configured-range coverage; actual AquaCrop prior-range simulation NOT RUN because an accepted parameter-draw bundle is absent. |
| `farm_twin.coach` | ✅ | ✅ | ❌ | ❌ | - | Coach package tests pass; PostgreSQL consent, user-data tombstone and offline queue adapters survive session restart; coach runtime service wiring and CVaR source data remain incomplete. |
| `farm_twin.core.config` | ✅ | ✅ | ✅ | ❌ | - | Pydantic settings configuration loaded in runtime |
| `farm_twin.core.errors` | ✅ | ✅ | ✅ | ❌ | - | Domain exceptions defined including MassBalanceError and MissingDataError |
| `farm_twin.core.ids` | ✅ | ✅ | ✅ | ❌ | - | Deterministic ID helpers implemented and tested |
| `farm_twin.core.provenance` | ✅ | ✅ | ✅ | ❌ | - | Implemented 5-way provenance with tests in test_scientific_kernels.py |
| `farm_twin.core.units` | ✅ | ✅ | ✅ | ❌ | - | Pint-based conversions tested in test_scientific_kernels.py |
| `farm_twin.data.ingestion.document_review` | ✅ | ✅ | ✅ | ❌ | - | Category-specific soil, water-quality and yield-history parser; review-confirmation tests and API/PostGIS workflow passed. OCR outputs remain low-confidence and require confirmation. |
| `farm_twin.db.models` | ✅ | ✅ | ✅ | ❌ | - | SQLAlchemy PostGIS models coded; upgrade/downgrade migration and ORM schema divergence verified on live PostGIS 16-3.4 (tests/test_migrations.py) |
| `farm_twin.db.repositories` | ✅ | ❌ | ❌ | ❌ | - | Repositories coded; live DB integration pending PostGIS daemon |
| `farm_twin.db.research_permissions` | ✅ | ✅ | ✅ | ❌ | - | PostGIS role grants and restricted worker tested in test_research_role_isolation.py. Deployment credentials require provisioning. |
| `farm_twin.domain.farm_state` | ✅ | ✅ | ✅ | ❌ | - | Unified state snapshots and deltas tested in test_p09_p16_contracts.py |
| `farm_twin.domain.property_plot` | ✅ | ✅ | ✅ | ❌ | - | Property and Plot schemas defined and validated in contract tests |
| `farm_twin.emulator` | ✅ | ✅ | ✅ | ❌ | - | Real AquaCrop 3.1.2 benchmark on 300 simulator outcomes measured 0.92 held-out season coverage; same-season calibrated multiplier comparison SS=0.78088 (paired scenario-bootstrap 95% interval 0.75094-0.81478), candidate CRPS 0.12921 vs baseline 0.87388, prediction-only ratio 153204x. NOT PROMOTED: only one held-out year and no prior promoted emulator parameter set; no field validation. |
| `farm_twin.gis.plot_geometry` | ✅ | ✅ | ✅ | ❌ | - | Explicit pyproj WGS84 to UTM 43N transformation and projected area calculations; real PostGIS geometry tests and Playwright geographic-coordinate test passed. |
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
| `farm_twin.ml.residual` | ✅ | ✅ | ❌ | ❌ | - | Season-blocked fitting and promotion guards tested in test_nonhalo_regressions.py. Independent promotion remains unverified. |
| `farm_twin.mlops` | ✅ | ✅ | ❌ | ❌ | - | MLOps unit tests and PostGIS restart test pass for registry, feature store and learning ledger; application service wiring and production training pipeline remain incomplete. |
| `farm_twin.models.crop.aquacrop_native` | ✅ | ✅ | ❌ | ❌ | - | AquaCrop modular kernel coded; Tunis wheat golden pending in Wave 2 |
| `farm_twin.models.crop.crop_library` | ✅ | ✅ | ✅ | ❌ | - | Wheat defined; analog crops need provenance and validation flags in Wave 2 |
| `farm_twin.models.crop.engine` | ✅ | ✅ | ✅ | ❌ | - | Pinned AquaCrop-OSPy 3.1.2 primary adapter passes all six Tunis rainfed yields, SMT70 irrigation, and daily CC goldens; field validation is not available and the native experimental implementation retains three strict xfails. |
| `farm_twin.models.crop.selection` | ✅ | ✅ | ✅ | ❌ | - | Reference adapter is default for worker/API; experimental native requires explicit request and environment gate. Native Tunis wheat yield, irrigation and canopy golden tests pass at original tolerances. Field validation remains open. |
| `farm_twin.models.et.reference_et` | ✅ | ✅ | ✅ | ❌ | - | FAO-56 PM Uccle Example 19 (3.9 +/- 0.05 mm/day) and monotonicity verified in tests/test_composed_engine.py |
| `farm_twin.models.hydraulics` | ✅ | ✅ | ✅ | ❌ | - | Emitter, Hazen-Williams, pump energy, uniformity and partial-wetting checks pass in tests/test_hydraulics.py; no installed-system validation. |
| `farm_twin.models.soil.nutrients` | ✅ | ✅ | ❌ | ❌ | - | Justes curve and gypsum equations coded; daily coupled ledger pending Wave 2 |
| `farm_twin.models.soil.pedotransfer` | ✅ | ✅ | ❌ | ❌ | - | Saxton-Rawls PTF implemented; worked test cases pending in Wave 2 |
| `farm_twin.models.soil.rothc` | ✅ | ✅ | ❌ | ❌ | - | 5-pool RothC monthly model coded; 1000-year equilibrium test pending Wave 2 |
| `farm_twin.models.soil.salinity` | ✅ | ✅ | ❌ | ❌ | - | Maas-Hoffman and S0 formulas implemented; marked unvalidated locally |
| `farm_twin.models.soil.water_balance` | ✅ | ✅ | ✅ | ❌ | - | 365-day fallow R14 closure (<0.5 mm) and curve number runoff verified in tests/test_composed_engine.py |
| `farm_twin.models.solar.agrivoltaics` | ✅ | ✅ | ✅ | ❌ | - | Agrivoltaic pmin/LER math tests pass; output remains must_show unvalidated and is not field validated. |
| `farm_twin.models.solar.pv_engine` | ✅ | ✅ | ✅ | ❌ | - | Solar position implemented with Michalsky (1988) algorithm and verified against Jodhpur D6 golden fixture (9 tests pass) |
| `farm_twin.models.solar.shading` | ✅ | ✅ | ✅ | ❌ | - | Shadow geometry and ray-cast oracle tests pass; field shading validation is absent. |
| `farm_twin.optimization.milp_cvar` | ✅ | ✅ | ❌ | ❌ | - | Pyomo formulation implemented; solver benchmark pending Wave 4 |
| `farm_twin.personalization` | ✅ | ✅ | ✅ | ❌ | - | W1-A profile, preferences, constraints and knowledge are implemented and exercised by personalization and API contract tests; no field validation evidence. |
| `farm_twin.research.fpo_milp` | ✅ | ✅ | ❌ | ❌ | - | Grade, lot, transport and delayed receipt accounting tested in test_fpo_recourse.py. |
| `farm_twin.research.water_replay` | ✅ | ✅ | ❌ | ❌ | - | Daily soil and channel replay tested in test_research_water.py. |
| `farm_twin.research.worker` | ✅ | ✅ | ✅ | ❌ | - | PostGIS study execution, cancellation and lease fencing tested in test_research_persistence.py and test_research_api.py. |
| `farm_twin.spacing` | ✅ | ✅ | ✅ | ❌ | - | W1-B taxonomy, density, spacing and stakeout kernels have passing tests; field stakeout accuracy not validated. |
| `farm_twin.state.engine` | ✅ | ✅ | ✅ | ❌ | - | build_composed_engine determinism, hindcast, and R14 MassBalanceError verified in tests/test_composed_engine.py |
| `farm_twin.state.hierarchy` | ✅ | ✅ | ✅ | ❌ | - | 5-level hierarchy resolution and dictionary merging tested in tests/test_personalization.py |
| `farm_twin.uncertainty.sensitivity` | ✅ | ✅ | ❌ | ❌ | - | Sobol sensitivity coded; Ishigami recovery test pending Wave 4 |
| `farm_twin.voi.value_of_information` | ✅ | ✅ | ❌ | ❌ | - | EVPI / EVSI calculation implemented; MeasurementRanker seam pending Wave 4 |
| `farm_twin.zones` | ✅ | ✅ | ✅ | ❌ | - | Zone layouts and coupling are implemented and covered by personalization tests; no field validation evidence. |

## 3. Complete Task Ledger (`tasks.yaml`)

| ID | Wave | Title | Tier | Status | Coded | Tested | Integrated | Validated | Pytest | Next Step |
|---|---|---|:---:|:---:|:---:|:---:|:---:|:---:|---|---|
| `T00` | SETUP | SETUP: repo layout map, spec digest, update log, task ledger, status tools, licence register | T1 | DONE | ✅ | ✅ | ✅ | ❌ | 15 passed, 2 failed | None (completed) |
| `WH-SKELETON` | WAVE_H | HALO SKELETON + SEAMS: types, config, protocols, stubs, B1-B8/A1-A8 tests, pyproject halo extra | T1 | DONE | ✅ | ✅ | ✅ | ❌ | 20 passed, 17 skipped, 2 xfailed | None (completed) |
| `W0-1` | WAVE_0 | BASELINE REPAIR: PV golden fix per D6 (+ 1-minute scan test) | T1 | DONE | ✅ | ✅ | ✅ | ❌ | 9 passed (full suite 28 passed, 17 skipped) | None (completed) |
| `W0-2` | WAVE_0 | BASELINE REPAIR: Alembic up/down against real PostGIS & ORM-schema divergence test | T1 | DONE | ✅ | ✅ | ✅ | ❌ | 3 passed (upgrade/downgrade cycle & ORM divergence verified on PostGIS 16-3.4) | None (completed) |
| `W0-3` | WAVE_0 | BASELINE REPAIR: Fix doc drift, crop validated API status, TEST_INDEX, CI check | T1 | DONE | ✅ | ✅ | ✅ | ❌ | 30 passed, 19 skipped | None (completed) |
| `W0-4` | WAVE_0 | BASELINE REPAIR: Reproduction scripts under experiments/ (E1-E4, HALO PoC inputs) | T1 | PARTIAL | ✅ | ✅ | ✅ | ❌ | Post-D8 script audit: honesty tests 4 passed; four E1-E4 scripts run and correctly report NOT RUN. Payoff/CVaR regression tests 12 passed (deterministic fixtures only). Historical E1-E4 outputs were static values, not reproducible measurements. | Add verified experiment-specific handlers and real inputs; synthetic fixtures validate schemas only. Current E1-E4 outputs must remain NOT RUN. |
| `W1-A` | WAVE_1 | PERSONALISATION: FarmerProfile, PreferenceProfile CRRA, ConstraintSet, LocalKnowledge, Zones, Hierarchy | T1 | DONE | ✅ | ✅ | ✅ | ❌ | 10 passed (full suite 42 passed, 17 skipped) | None (completed) |
| `W1-B` | WAVE_1 | SPACING: C1-C14 taxonomy, CropSpacingProfile, planting points in polygon, CC0, Holliday/Duncan | T1 | DONE | ✅ | ✅ | ✅ | ❌ | 7 passed (full suite 49 passed, 17 skipped) | None (completed) |
| `W2-A` | WAVE_2 | ENGINE: Composed engine (ET0, layered water balance, AquaCrop, salinity, nutrients, RothC, Tunis golden) | T1 | PASS1 | ✅ | ✅ | ✅ | ❌ | Native and reference Tunis wheat golden cases pass at original tolerances. Native remains experimental and field validation is outstanding. | Reference engine is the only default; native remains explicitly gated experimental. Field validation and performance acceptance remain open. |
| `W2-B` | WAVE_2 | CROP LIBRARY: Crop library with parameter provenance, analog placeholders, out-of-process DSSAT adapter | T1 | PASS1 | ✅ | ✅ | ✅ | ❌ | DSSAT availability/no-autoswitch plus crop-library suite: 7 passed; Ruff and docker compose config passed. Container execution NOT RUN: binary absent. | DSSAT container NOT RUN: no binary or licensed install is present. Exact command after provisioning: docker compose --profile dssat run --rm dssat_smoke; exit 77 means unavailable. Input formatting is not scientific validation. |
| `W2-C` | WAVE_2 | INGESTION: Provider live verification, report ingestion, Sentinel-2 mixed-pixel policy & HALO hook | T1 | PARTIAL | ✅ | ✅ | ✅ | ❌ | Provider resilience, recorded response fixtures, NASA missing sentinel, ingestion and live readiness/PostGIS: 10 passed; Ruff passed. Existing Open-Meteo/NASA live capture is separately recorded; no live requests in this item. | Complete direct operational verification when provider availability and credentials permit; obtain Agmarknet API key/resource id and registered IMD NetCDF files/variable mapping. |
| `W3-HYD` | WAVE_3 | HYDRAULICS: Emitter q=k*h^x, Hazen-Williams, EU, pump kW/energy, dual-Kc partial wetting | T1 | PASS1 | ✅ | ✅ | ✅ | ❌ | 3 passed | PASS2: Multi-manifold network tree solver & spatial EU |
| `W3-SHD` | WAVE_3 | SHADING & PV: 3D obstacles, shadow polygons, Perez PV chain, agrivoltaic strip ground-radiation | T1 | PASS1 | ✅ | ✅ | ✅ | ❌ | 12 passed (3 shading + 9 PV golden) | PASS2: Full daily hourly shading integration with FarmStateEngine |
| `W3-ASM` | WAVE_3 | DATA ASSIMILATION: EnKF with inflation/localisation, accepting external initial ensemble | T1 | PASS1 | ✅ | ✅ | ✅ | ❌ | 4 passed including exact seeded scalar Kalman equality | Couple daily assimilation to FarmStateEngine; external initial ensemble and deterministic scalar equality are verified |
| `W3-CAL` | WAVE_3 | CALIBRATION SEAM: CalibrationBackend Protocol, MultiplierBackend, AbcSmcBackend, HaloBackend stub | T1 | PASS1 | ✅ | ✅ | ✅ | ❌ | 4 passed including plot n_obs and contraction rules | PASS2: Full hierarchical MCMC/ABC-SMC over all crop parameters |
| `W3-GATE` | WAVE_3 | PROMOTION GATE: Persisted promotion gate, leave-one-season-out CRPS, baseline ladder, drift monitor | T1 | PASS1 | ✅ | ✅ | ✅ | ❌ | 4 passed including fair identical-season CRPS comparison | PASS2: DB-backed CalibrationRepo persistence & PIT histogram test |
| `W3-GP` | WAVE_3 | SPATIAL SOIL GP: Kriging / Gaussian Process soil property mapping with LOO CV | T2 | PASS1 | ✅ | ✅ | ✅ | ❌ | 2 passed including brute-force LOO refit agreement | PASS2: Anisotropic Matern 5/2 & multi-depth GP kriging |
| `W3-EMU` | WAVE_3 | FASTTWIN EMULATOR: Latin hypercube/Sobol, GBDT/NN, split-conformal intervals, input-range guard | T1 | PASS1 | ✅ | ✅ | ✅ | ❌ | 15 tests passed; AquaCrop-OSPy 3.1.2, 460 plot-seasons, 19 forward held-out year blocks. Skill 0.4596 (year-block bootstrap 95% CI 0.3516–0.5757); RMSE 0.5623 vs multiplier 1.0406 t/ha; CRPS 0.3284 vs 0.8425; 90% interval coverage 0.7342. NOT PROMOTED: coverage and physical sanity gates failed, out-of-range folds exist, no prior promoted version. | Resolve interval calibration, physical sanity and input-range failures; recover prior promoted parameter version; only then rerun promotion gate. |
| `W4-A` | WAVE_4 | DECISION & FINANCE: Payoff tables, CVaR MILP, Pyomo + HiGHS, financial metrics, MeasurementRanker | T2 | PASS1 | ✅ | ✅ | ✅ | ❌ | 4 passed; full specification values retained in RESULT_W3.md | PASS2: Multi-year stochastic solver & Pyomo/HiGHS (when highspy allowlisted) |
| `W4-B` | WAVE_4 | API & OPERATIONS: 501 operations, RBAC, leased job queue, TS typegen, contract tests, compose | T2 | PARTIAL | ✅ | ✅ | ✅ | ❌ | Focused PostGIS onboarding/privacy/rate-limit tests passed; final full suite 258 passed, 17 skipped, 3 xfailed; /health ok, /ready ready, migration 0006 active; full Playwright 25 passed, 1 expected skip. | Complete remaining V2-10 science adapters and response schemas; production authentication/provider configuration and full contract coverage remain open |
| `W5-A` | WAVE_5 | FRONTEND: React production UI, demo mode banner, split tool, plant spacing & drip views, a11y | T2 | PASS1 | ✅ | ✅ | ✅ | ❌ | 46 frontend unit tests passed; production TypeScript/Vite build passed; full desktop/mobile Playwright matrix: 25 passed, 1 expected skip; serious/critical axe scans passed. | Translate remaining App/FarmSetup/document workflow strings to Hindi; finish upload retry/history and field usability evidence. Optimizer stays NOT CONFIGURED without measured payoff/capex inputs. |
| `W5-B` | WAVE_5 | FARM COACH: Welcome, situation questionnaire, Today screen, voice/text, PWA, PDF stake-out sheet | T2 | PARTIAL | ✅ | ✅ | ❌ | ❌ | 11 passed (focused); consent/queue persistence and product integration remain partial | Integrate consent and offline queue with durable application services; verify farmer PDF layout and display flows |
| `W5-C` | WAVE_5 | AGENTS: LangGraph supervisor + workers, tool catalogue, durable checkpointing, approval tokens | T2 | PARTIAL | ✅ | ✅ | ❌ | ❌ | Agent/deep/runtime/PostGIS restart selection: 24 passed; agent-focused rerun after lint cleanup: 23 passed; Ruff passed. Deterministic groundedness suite 50/50 (1.00), refusal 4/4 (100%), six prompt-injection variants refused unsupported claims; approval reuse/expiry/wrong-args tests passed. | Wire a graph-native persistent checkpointer and durable approval-token use/audit; restart test currently verifies raw PostgreSQL checkpoint row round-trip, not graph continuation. Production model groundedness/injection validation remains NOT RUN with FakeLLM only. |
| `W6-A` | WAVE_6 | MLOPS: Dataset versioning, feature store with leakage tests, model registry, feedback loop T1-T18 | T3 | PARTIAL | ✅ | ✅ | ❌ | ❌ | 7 focused tests passed; registry, feature store and feedback ledger remain in-memory | Persist registry/feedback, finish production pipeline training and metadata wiring, and add calibration pipeline integration tests |
| `W6-B` | WAVE_6 | VISION: Permissive backbone point-supervised density-map counting, photo protocol, experimental design | T3 | PARTIAL | ✅ | ✅ | ❌ | ❌ | 5 focused tests passed; model training NOT RUN (no permissive backbone weights supplied) | Supply a reviewed permissive backbone and weights before training; add field photo datasets and measure count error on held-out fields/dates |
| `W6-C` | WAVE_6 | VALIDATION: Pilot protocol, immutable pre-registered predictions, skill vs baselines | T3 | PARTIAL | ✅ | ✅ | ❌ | ❌ | 5 named tests passed; no real field evidence is linked and validation remains NO | Collect and link real evidence from at least two seasons; agronomist reviews criteria before any validated status changes |
| `W6-D` | WAVE_6 | HARDENING: Profiling, load testing, security review, privacy consent/delete, runbooks | T3 | PARTIAL | ✅ | ✅ | ✅ | ❌ | Security/SBOM/hardening tests: 10 passed; focused real-PostGIS API security selection: 8 passed; Ruff passed; license audit clean; heuristic repository secret scan clean; pip check clean; 131-component SBOM generated. pip-audit NOT RUN: command absent. | Install/run an approved vulnerability scanner, provision operational malware scanning and retention policy, and complete threat-model and production recovery review. Current upload path fails closed without scanner. |
| `FINAL-HALO` | FINAL | FINAL: HALO Integration Checklist & Verification (RESULT_INTEGRATION.md) | T1 | PARTIAL | ✅ | ✅ | ✅ | ❌ | 7 passed, 17 skipped in HALO package group; 2 conformance tests passed | Developer implements HALO milestones M0-M7 and supplies simulator, field observations, posterior diagnostics and validation evidence |
| `TYPES` | FINAL | TYPES AND LINT: core mypy cleanup, CI ratchet, Ruff findings | T2 | PARTIAL | ✅ | ✅ | ✅ | ❌ | Docker mypy 1.18.2/Python 3.11, source mounted from workspace: full package 401 diagnostics; measured package diagnostics core 0, domain 0, state 18, models 82, calibration 17, emulator 11, api 181, mlops 10, agents 10. Counts overlap through imports. | Reduce state/models/calibration/emulator/api/mlops/agents diagnostics batch by batch, lowering CI ceilings only after a measured Docker pass. |
| `COVERAGE` | FINAL | COVERAGE: raise whole-package branch and statement evidence toward 75 percent | T2 | PARTIAL | ✅ | ✅ | ✅ | ❌ | Pinned Python 3.11.7 full run: 258 passed, 17 skipped, 3 xfailed in 107.65 s; whole-package coverage 70 percent (9896 statements, 2929 missed) | Continue meaningful tests for active low-coverage API, repository, agrivoltaic and PV behavior; whole-package coverage is 70%, below 75%. |
| `FINAL-REPORT` | FINAL | FINAL: phase evidence, known deviations, and developer handoff report | T1 | PARTIAL | ✅ | ✅ | ✅ | ❌ | N/A documentation; full suite: 258 passed, 17 skipped, 3 xfailed; coverage 70%; frontend unit 46 passed; Playwright 25 passed, 1 expected skip; build, Ruff, pip check, Compose, heuristic secrets and licence audit passed. | Review blockers in docs/PENDING.md, then begin P09; retain developer-owned HALO boundary. |
| `PERFORMANCE` | FINAL | Edition 1 scenario runtime benchmarks | T2 | PARTIAL | ✅ | ✅ | ❌ | ❌ | Reference-engine repeat workload: 100 calls across the bundled 243-day 1979-1980 wheat season took 200.2601 s (2.0026 s/call), warm-up excluded; full reference engine used, emulator not used. | Implement an explicit vectorized/batched scenario runner and obtain a legitimate ten-year forcing dataset; profile reference and any explicitly non-promoted emulator separately. |
| `HALO-SEAMS` | FINAL | Non-HALO observation, uncertainty and resumable simulation seams | T2 | PARTIAL | ✅ | ✅ | ✅ | ❌ | 13 passed across resumable runner, real PostGIS observation store, parameter-draw adapter, Sentinel hook, EnKF and ingestion; 10,000 synthetic callback records completed/resumed with 0.80 configured-range coverage. | Supply accepted posterior/prior draws and ten-year weather; do not promote emulator until D1 gates pass; HALO owner implements internals. |
| `N01` | NON_HALO | Non-HALO study execution, evidence boundaries and research safeguards | T2 | PASS1 | ✅ | ✅ | ✅ | ❌ | Native wheat golden tests pass without xfail. See docs/research/nonhalo_completion.md for current suite results. | Supply independent field data and provision production roles. Native wheat reference checks pass; field validation remains open. |
