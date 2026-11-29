# Release status

Generated from `status.yaml`. `Validated` remains NO unless a real evidence link is reviewed.

| Module | Coded | Tested | Integrated | Validated | Evidence |
|---|:---:|:---:|:---:|:---:|---|
| `experiments.pilot_protocol` | YES | YES | NO | NO | 5 pilot protocol tests pass; skill/baseline, season coverage, fair CRPS/PIT and evidence-link gates exist; no field validation evidence is linked |
| `farm_twin.agents` | YES | YES | NO | NO | 16 focused tests pass and the full suite passes; governed tool registry, approval/gates/groundedness and optional graph fallback exist; persistent checkpoint/audit and service workers remain incomplete |
| `farm_twin.assimilation` | NO | NO | NO | NO | To be coded in Wave 3 (W3-ASM) |
| `farm_twin.calibration.backends` | NO | NO | NO | NO | To be coded in Wave 3 (W3-CAL) |
| `farm_twin.coach` | YES | YES | NO | NO | 11 focused tests pass; core questionnaire, Today, PDF, consent/queue, contracts, confidence and explain exist; consent/queue are in-memory and CVaR mapping is an explicit placeholder |
| `farm_twin.core.config` | YES | YES | YES | NO | Pydantic settings configuration loaded in runtime |
| `farm_twin.core.errors` | YES | YES | YES | NO | Domain exceptions defined including MassBalanceError and MissingDataError |
| `farm_twin.core.ids` | YES | YES | YES | NO | Deterministic ID helpers implemented and tested |
| `farm_twin.core.provenance` | YES | YES | YES | NO | Implemented 5-way provenance with tests in test_scientific_kernels.py |
| `farm_twin.core.units` | YES | YES | YES | NO | Pint-based conversions tested in test_scientific_kernels.py |
| `farm_twin.db.models` | YES | YES | YES | NO | SQLAlchemy PostGIS models coded; upgrade/downgrade migration and ORM schema divergence verified on live PostGIS 16-3.4 (tests/test_migrations.py) |
| `farm_twin.db.repositories` | YES | NO | NO | NO | Repositories coded; live DB integration pending PostGIS daemon |
| `farm_twin.domain.farm_state` | YES | YES | YES | NO | Unified state snapshots and deltas tested in test_p09_p16_contracts.py |
| `farm_twin.domain.property_plot` | YES | YES | YES | NO | Property and Plot schemas defined and validated in contract tests |
| `farm_twin.emulator` | NO | NO | NO | NO | To be coded in Wave 3 (W3-EMU) |
| `farm_twin.halo.config` | YES | YES | YES | NO | App C defaults verified in tests/halo/test_types.py |
| `farm_twin.halo.context` | NO | NO | NO | NO | Stub only (NotImplementedError) |
| `farm_twin.halo.design` | NO | NO | NO | NO | Stub only (NotImplementedError) |
| `farm_twin.halo.diagnostics` | NO | NO | NO | NO | Stub only (NotImplementedError) |
| `farm_twin.halo.discrepancy` | NO | NO | NO | NO | Stub only (NotImplementedError) |
| `farm_twin.halo.encoder` | NO | NO | NO | NO | Stub only (NotImplementedError) |
| `farm_twin.halo.flows` | NO | NO | NO | NO | Stub only (NotImplementedError) |
| `farm_twin.halo.hierarchy` | NO | NO | NO | NO | Stub only (NotImplementedError) |
| `farm_twin.halo.infer` | NO | NO | NO | NO | Stub only (NotImplementedError) |
| `farm_twin.halo.interfaces` | YES | YES | YES | NO | Runtime protocols verified in tests/halo/test_types.py |
| `farm_twin.halo.obs_process` | NO | NO | NO | NO | Stub only (NotImplementedError) |
| `farm_twin.halo.plotpure.baseline_naive` | NO | NO | NO | NO | Stub only (NotImplementedError) |
| `farm_twin.halo.plotpure.geometry` | NO | NO | NO | NO | Stub only (NotImplementedError) |
| `farm_twin.halo.plotpure.operator` | NO | NO | NO | NO | Stub only (NotImplementedError) |
| `farm_twin.halo.plotpure.synth_mixtures` | NO | NO | NO | NO | Stub only (NotImplementedError) |
| `farm_twin.halo.plotpure.temporal_prior` | NO | NO | NO | NO | Stub only (NotImplementedError) |
| `farm_twin.halo.plotpure.unmixing` | NO | NO | NO | NO | Stub only (NotImplementedError) |
| `farm_twin.halo.poc_baseline` | NO | NO | NO | NO | Stub only (NotImplementedError) |
| `farm_twin.halo.prior` | NO | NO | NO | NO | Stub only (NotImplementedError) |
| `farm_twin.halo.registry` | NO | NO | NO | NO | Stub only (NotImplementedError) |
| `farm_twin.halo.sim.aquacrop_wrapper` | NO | NO | NO | NO | Stub only (NotImplementedError) |
| `farm_twin.halo.sim.external_audit` | NO | NO | NO | NO | Stub only (NotImplementedError) |
| `farm_twin.halo.tokenizer` | NO | NO | NO | NO | Stub only (NotImplementedError) |
| `farm_twin.halo.train` | NO | NO | NO | NO | Stub only (NotImplementedError) |
| `farm_twin.halo.types` | YES | YES | YES | NO | Types, Enums, and Pydantic models verified in tests/halo/test_types.py |
| `farm_twin.hardening` | YES | YES | YES | NO | Security/privacy review, operational runbooks, CycloneDX SBOM and license audit, tested backup/restore, and 100-request API load evidence are present; durable privacy workflows and production controls remain pending |
| `farm_twin.ml` | YES | YES | NO | NO | 5 named NumPy/photo/split/metric/canopy/power tests pass; count-model training NOT RUN because no permissive weights are present; canopy estimate has must_show unvalidated flag |
| `farm_twin.mlops` | YES | YES | NO | NO | 7 focused tests pass for immutable content manifests, as-of leakage, gate decisions, feedback attribution, season-blocked conformal and gated pipelines; runtime stores remain in-memory |
| `farm_twin.models.crop.aquacrop_native` | YES | YES | NO | NO | AquaCrop modular kernel coded; Tunis wheat golden pending in Wave 2 |
| `farm_twin.models.crop.crop_library` | YES | YES | YES | NO | Wheat defined; analog crops need provenance and validation flags in Wave 2 |
| `farm_twin.models.et.reference_et` | YES | YES | YES | NO | FAO-56 PM Uccle Example 19 (3.9 +/- 0.05 mm/day) and monotonicity verified in tests/test_composed_engine.py |
| `farm_twin.models.hydraulics` | NO | NO | NO | NO | To be coded in Wave 3 (W3-HYD) |
| `farm_twin.models.soil.nutrients` | YES | YES | NO | NO | Justes curve and gypsum equations coded; daily coupled ledger pending Wave 2 |
| `farm_twin.models.soil.pedotransfer` | YES | YES | NO | NO | Saxton-Rawls PTF implemented; worked test cases pending in Wave 2 |
| `farm_twin.models.soil.rothc` | YES | YES | NO | NO | 5-pool RothC monthly model coded; 1000-year equilibrium test pending Wave 2 |
| `farm_twin.models.soil.salinity` | YES | YES | NO | NO | Maas-Hoffman and S0 formulas implemented; marked unvalidated locally |
| `farm_twin.models.soil.water_balance` | YES | YES | YES | NO | 365-day fallow R14 closure (<0.5 mm) and curve number runoff verified in tests/test_composed_engine.py |
| `farm_twin.models.solar.agrivoltaics` | NO | NO | NO | NO | To be coded in Wave 3 (W3-SHD) |
| `farm_twin.models.solar.pv_engine` | YES | YES | YES | NO | Solar position implemented with Michalsky (1988) algorithm and verified against Jodhpur D6 golden fixture (9 tests pass) |
| `farm_twin.models.solar.shading` | NO | NO | NO | NO | To be coded in Wave 3 (W3-SHD) |
| `farm_twin.optimization.milp_cvar` | YES | YES | NO | NO | Pyomo formulation implemented; solver benchmark pending Wave 4 |
| `farm_twin.personalization` | NO | NO | NO | NO | To be coded in Wave 1 (W1-A) |
| `farm_twin.spacing` | NO | NO | NO | NO | To be coded in Wave 1 (W1-B) |
| `farm_twin.state.engine` | YES | YES | YES | NO | build_composed_engine determinism, hindcast, and R14 MassBalanceError verified in tests/test_composed_engine.py |
| `farm_twin.state.hierarchy` | YES | YES | YES | NO | 5-level hierarchy resolution and dictionary merging tested in tests/test_personalization.py |
| `farm_twin.uncertainty.sensitivity` | YES | YES | NO | NO | Sobol sensitivity coded; Ishigami recovery test pending Wave 4 |
| `farm_twin.voi.value_of_information` | YES | YES | NO | NO | EVPI / EVSI calculation implemented; MeasurementRanker seam pending Wave 4 |
| `farm_twin.zones` | NO | NO | NO | NO | To be coded in Wave 1 (W1-A) |
