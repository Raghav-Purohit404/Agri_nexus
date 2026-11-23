# Specification to Repository Path Mapping

This document maps all logical paths, module names, and architectural components referenced in the four authoritative specs (FarmTwin V2 Prompt Series, Build Your Own Farm Brain, HALO Technical Model Specification, and Farm Digital Twin Master Technical Reference) to concrete file paths in this repository.

| Spec Logical Path / Concept | Concrete Repo File Path | Wave / Tier | Notes / Current Status |
|---|---|---|---|
| **Core & Foundation** | | | |
| `core/provenance.py` | `farm_twin/core/provenance.py` | T00 / T1 | Five-way provenance (MEASURED, IMPORTED, ESTIMATED, MODEL_PREDICTED, MISSING) |
| `core/units.py` | `farm_twin/core/units.py` | T00 / T1 | SI/agronomic unit conversions (Pint integration) |
| `core/errors.py` | `farm_twin/core/errors.py` | T00 / T1 | Domain exceptions (MassBalanceError, MissingDataError) |
| `core/ids.py` | `farm_twin/core/ids.py` | T00 / T1 | Deterministic ID generation (ULID/hash-based) |
| `core/config.py` | `farm_twin/core/config.py` | T00 / T1 | Pydantic v2 application configuration |
| **HALO Seams & Interfaces** | | | |
| `halo/interfaces.py` | `farm_twin/halo/interfaces.py` | Wave H / T1 | Seam Protocols: SimulatorProtocol, EmulatorProtocol, ObservationStoreProtocol, ParameterSetRegistryProtocol, PromotionGateProtocol, PlannerUtilityProtocol, MeasurementRanker, CalibrationBackend |
| `halo/types.py` | `farm_twin/halo/types.py` | Wave H / T1 | Modality Enum, ObservationTuple, ObservationSet, PosteriorResult, CalibrationMeta |
| `halo/config.py` | `farm_twin/halo/config.py` | Wave H / T1 | HaloConfig (App. C hyperparameters) |
| `halo/*.py` | `farm_twin/halo/*.py` | Wave H / T1 | Stubs only with exact math, steps, types, and NotImplementedError |
| **Domain & Personalisation (V2-01)** | | | |
| `domain/property_plot.py` | `farm_twin/domain/property_plot.py` | W0 / W1 | Property, Plot, Farm models |
| `personalization/profile.py` | `farm_twin/personalization/profile.py` | W1-A / T1 | FarmerProfile, PreferenceProfile (CRRA utility, CE, lottery questions) |
| `personalization/constraints.py`| `farm_twin/personalization/constraints.py`| W1-A / T1 | ConstraintSet (labour person-days/week, cash/credit, power hours) |
| `personalization/knowledge.py` | `farm_twin/personalization/knowledge.py` | W1-A / T1 | LocalKnowledgeEntry |
| `zones/layout.py` | `farm_twin/zones/layout.py` | W1-A / T1 | Zone, ZoneLayout, Obstacle (polygon, height +- sigma), area conservation |
| `state/hierarchy.py` | `farm_twin/state/hierarchy.py` | W1-A / T1 | Generic -> Regional -> Farm -> Plot -> Zone resolution |
| `state/coupling.py` | `farm_twin/state/coupling.py` | W1-A / T1 | CouplingRegistry, edges, 1-day lag |
| **Plant Spacing (V2-02)** | | | |
| `spacing/taxonomy.py` | `farm_twin/spacing/taxonomy.py` | W1-B / T1 | C1-C14 crop geometry categories |
| `spacing/profile.py` | `farm_twin/spacing/profile.py` | W1-B / T1 | CropSpacingProfile, min/typ/max, null!=0, citation/provenance |
| `spacing/engine.py` | `farm_twin/spacing/engine.py` | W1-B / T1 | Planting point generation, concave polygon inset, edge effects, CC0 |
| `spacing/density.py` | `farm_twin/spacing/density.py` | W1-B / T1 | Holliday & Duncan yield-density fitting, economic optimum rho* |
| `spacing/stakeout.py` | `farm_twin/spacing/stakeout.py` | W1-B / T1 | Stake-out sheets in farmer units (feet/inches/m) |
| **Engine & Scientific Models (V2-03, V2-04)** | | | |
| `state/engine.py` | `farm_twin/state/engine.py` | W2-A / T1 | 10-step water balance, 16-step AquaCrop daily order, mass balance checks |
| `models/et/reference_et.py` | `farm_twin/models/et/reference_et.py` | W2-A / T1 | FAO-56 Penman-Monteith (E5.1-E5.9), Hargreaves fallback |
| `models/soil/water_balance.py` | `farm_twin/models/soil/water_balance.py`| W2-A / T1 | Two-stage evaporation, REW, Ksat, redistribution, capillary rise |
| `models/soil/pedotransfer.py` | `farm_twin/models/soil/pedotransfer.py` | W2-A / T1 | Saxton-Rawls PTF (E6.1-E6.5) |
| `models/soil/salinity.py` | `farm_twin/models/soil/salinity.py` | W2-A / T1 | S0 salt mass, Maas-Hoffman, SAR, LR, leaching fraction |
| `models/soil/nutrients.py` | `farm_twin/models/soil/nutrients.py` | W2-A / T1 | N mineral/organic pools, Justes dilution, P/K, gypsum requirement |
| `models/soil/rothc.py` | `farm_twin/models/soil/rothc.py` | W2-A / T1 | Monthly RothC 5-pool carbon turnover (DPM, RPM, BIO, HUM, IOM) |
| `models/crop/aquacrop_native.py`| `farm_twin/models/crop/aquacrop_native.py`| W2-A / T1 | AquaCrop daily execution, GDD, canopy, transpiration, biomass, yield |
| `models/crop/crop_library.py` | `farm_twin/models/crop/crop_library.py` | W2-B / T1 | Parameter-level provenance, analog placeholders, validation flags |
| `models/crop/dssat_adapter.py` | `farm_twin/models/crop/dssat_adapter.py` | W2-B / T2 | Out-of-process DSSAT container runner |
| **Data Ingestion & GIS (V2-05)** | | | |
| `data/providers/weather_providers.py`| `farm_twin/data/providers/weather_providers.py`| W2-C / T1 | Open-Meteo, NASA POWER, IMD blending |
| `data/providers/soil_providers.py` | `farm_twin/data/providers/soil_providers.py` | W2-C / T1 | ISRIC SoilGrids v2 |
| `data/providers/market_providers.py`| `farm_twin/data/providers/market_providers.py`| W2-C / T2 | Agmarknet commodity prices |
| `data/ingestion/soil_report.py` | `farm_twin/data/ingestion/soil_report.py`| W2-C / T2 | XLSX/PDF soil test parsing, extraction method capture |
| `gis/sentinel.py` | `farm_twin/gis/sentinel.py` | W2-C / T1 | Sentinel-2 indices (NDVI, NDMI, fCover), SCL filter, mixed-pixel policy |
| `gis/plot_geometry.py` | `farm_twin/gis/plot_geometry.py` | W2-C / T1 | UTM 43 / EPSG:32643 transformations, area calculation |
| **Hydraulics & Solar (V2-06, V2-07)** | | | |
| `models/hydraulics/drip.py` | `farm_twin/models/hydraulics/drip.py` | W3-HYD / T1 | Emitter q = k*h^x, Hazen-Williams, EU, pump kW, dual-Kc wetting |
| `models/solar/pv_engine.py` | `farm_twin/models/solar/pv_engine.py` | W3-SHD / T1 | Solar position, Erbs, Perez transposition, IAM, Faiman, soiling |
| `models/solar/shading.py` | `farm_twin/models/solar/shading.py` | W3-SHD / T1 | 3D obstacle extrusion, shadow polygons, sun fraction per zone |
| `models/solar/agrivoltaics.py` | `farm_twin/models/solar/agrivoltaics.py`| W3-SHD / T2 | Strip geometry, SVF, ground radiation, shade response RY = f^beta |
| **Learning, Calibration & MLOps (V2-08, V2-14)** | | | |
| `assimilation/enkf.py` | `farm_twin/assimilation/enkf.py` | W3-ASM / T1 | Ensemble Kalman Filter, localization, inflation, external ensemble |
| `calibration/backends.py` | `farm_twin/calibration/backends.py` | W3-CAL / T1 | CalibrationBackend: MultiplierBackend, AbcSmcBackend, HaloBackend stub |
| `calibration/hierarchy.py` | `farm_twin/calibration/hierarchy.py` | W3-CAL / T1 | Hierarchical Bayes fitting (E15.1-E15.3), shrinkage vs n |
| `calibration/promotion_gate.py`| `farm_twin/calibration/promotion_gate.py`| W3-GATE / T1 | Candidate promotion gate, leave-one-season-out CRPS, baseline ladder |
| `emulator/fast_twin.py` | `farm_twin/emulator/fast_twin.py` | W3-EMU / T1 | FastTwin: LHS/Sobol, GBDT/NN, split-conformal, input-range guard |
| `mlops/registry.py` | `farm_twin/mlops/registry.py` | W6-A / T3 | Model registry (candidate->validated->active->retired) |
| `mlops/feature_store.py` | `farm_twin/mlops/feature_store.py` | W6-A / T3 | Prediction-time features only, leakage tests |
| **Decision & Optimization (V2-09)** | | | |
| `optimization/milp_cvar.py` | `farm_twin/optimization/milp_cvar.py` | W4-A / T2 | CVaR MILP (Rockafellar-Uryasev), Pyomo + HiGHS |
| `optimization/scheduler.py` | `farm_twin/optimization/scheduler.py` | W4-A / T2 | CP-SAT labour and power window scheduling |
| `models/finance/cashflow.py` | `farm_twin/models/finance/cashflow.py` | W4-A / T2 | NPV, IRR, EAA, BCR, LCOE, EMI calculations |
| `voi/value_of_information.py` | `farm_twin/voi/value_of_information.py` | W4-A / T2 | EVPI, EVSI, MeasurementRanker protocol, Sobol fallback |
| **API, Operations & UI (V2-10 - V2-13)** | | | |
| `api/routers.py` | `farm_twin/api/routers.py` | W4-B / T2 | FastAPI route handlers for operations |
| `api/jobs.py` | `farm_twin/api/jobs.py` | W4-B / T2 | Leased job queue with idempotency and cancel support |
| `frontend/` | `frontend/` | W5-A / T2 | React/TypeScript web interface |
| `coach/service.py` | `farm_twin/coach/service.py` | W5-B / T2 | Farm Coach service, vernacular text/voice, stake-out sheet export |
| `agents/graph.py` | `farm_twin/agents/graph.py` | W5-C / T2 | LangGraph supervisor and domain workers |
| `agents/governance.py` | `farm_twin/agents/governance.py` | W5-C / T2 | Single-use scoped HMAC approval tokens |
