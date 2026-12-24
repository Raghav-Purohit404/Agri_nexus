# Farm Twin Research Engineering Report V2

## Executive summary

The existing research prototypes now have a relational PostGIS evidence layer, historical snapshots, a checkpointed synthetic worker, scenario optimization and historical climate comparisons. The implementation is substantially deeper and remains partially complete. Independent field validation, production outcome isolation and several requested study workflows remain outstanding. No research paper is ready for publication.

## Baseline and reused functionality

The previous report recorded 276 passing Python tests, 17 skipped, 3 expected failures, 46 frontend tests and 79% research coverage. Existing FastAPI, PostgreSQL/PostGIS, worker queue, React, AquaCrop and the daily layered water balance are reused. HALO internals and the protected books were left untouched. Changes remain unstaged on local main.

## Changes and architecture

Migrations 0007 and 0008 add research datasets, revisions, snapshots and membership, executions, decisions, outcomes, artifact references and dataset ownership. Immutable tables use append-only database triggers. The repository filters by availability, ingestion, revision, farm and consent scope. Historical snapshot hashes use canonical serialization. The API supports dataset import, snapshots, execution creation, status, cancellation and resume. A worker checkpoints a deterministic synthetic heat task. Summary artifacts are persisted with their hashes.

The architecture diagram is in architecture_v2.md. Outcome access uses a separate interface. Independent database roles and separate worker credentials are still needed to enforce the boundary at deployment. The current consent scope is a filter, not a complete revocation workflow. The SQLite backend remains available for offline work.

The existing React application has a research data workspace, snapshot controls and execution lifecycle controls. The prior research selector displays downloadable results. Dedicated climate, irrigation, FPO and quantum dashboards remain incomplete. The research interface is marked for research use.

## Scientific implementation

FT01 adds censoring likelihoods, paired weather-stage simulation, logistic and isotonic calibration, response-mechanism sensitivity and causal climate features. The stage model uses regularized group effects. The heat decision minimizes expected false-alarm and miss loss with a deadline-aware query. A complete hierarchical cultivar and bahar fit and a calibrated multi-question policy remain outstanding.

FT02 adds a scenario MILP with shared first-slot assignments, water volumes, startup capacity, weighted deficits and optional CVaR. The later slots assume full scenario revelation. A censored logistic outage model estimates conditional survival. Proposed litres can be converted to mm and replayed through the existing daily layered water balance. Storage, transit and multistage non-anticipativity are incomplete.

FT03 adds a bounded two-stage MILP with integer-paise advances, inventory, grade transitions, spoilage, transport, delayed receipts, borrowing and optional CVaR. Scenario harvest already encodes withdrawals. Fairness constraints, buyer rejection and detailed settlement reporting remain incomplete. The small enumeration oracle is retained.

FT04 adds bounded circuit training and depth, entanglement, noise and shot ablations. Existing classical baselines remain available. Training uses exact local simulation and a simplified global noise mixture. No hardware jobs were submitted. End-to-end matched tuning budgets and independent policy tasks remain incomplete.

## Mathematical assumptions

The equations and limitations are detailed in mathematics_v2.md. Heat exposure does not establish damage. Irrigation rewards and crop response require independent calibration. FPO quantities are continuous kg and advances are integer paise. A scenario is not an independent agricultural observation. Field evaluation remains blocked without independent data.

## Providers and historical evidence

Open-Meteo returned 12,419 daily records per location for Jodhpur, Pune, Nagpur and Coimbatore during 1991–2024. These are gridded retrospective estimates. NOAA returned 1,884 monthly Niño 3.4 records and the content-addressed offline replay matched. Raw responses were kept outside Git. Source links, hashes and access limitations are in provider_results_v2.md. IMD and AGMARKNET are unconfigured. ERA5 and seasonal forecast access were not tested.

The historical benchmark compares 3, 5, 10 and 30-year local means with an unadjusted pooled mean on the same 16 region-year targets. RMSE in mm/year was 289.58, 291.35, 318.39, 391.85 and 506.58 respectively. The sample is small and dependent. Current-vintage data do not establish issue-time availability. No causal ENSO conclusion follows.

## Experiment configurations and results

The four CLI benchmarks ran with seed 20261214. FT01 retained the 0.66 decision threshold example and the earlier synthetic interval spanning zero. FT02 retained 120 reward triples and 32 paths. Its added scenario MPC returned OPTIMAL with objective 23.0. FT03 retained the INR 600 and 120 kg example. Its added scenario MILP returned OPTIMAL, advances of 100 and 0 paise, objective -100 and gap 0. FT04 ran 16 circuit ablations over depth, entanglement, noise and shots. The earlier five-bit saturation diagnostic still applies. The ablation is a single-seed demonstration.

Instrumented wall times were approximately 5.87 s for FT01, 54.85 s for FT02, 0.47 s for FT03 and 27.72 s for FT04. Tracing and concurrent tests affect these measurements. Process RSS profiling was added after these runs and was tested separately. GPU time and memory were not measured.

## Statistical evaluation

The protocol model freezes endpoint, comparator, margin, guardrails, split, seeds and budget into a fingerprint. Paired bootstrap, permutation, moving-block intervals and Holm correction remain available. Protocol evaluation returns INSUFFICIENT_EVIDENCE with fewer than two blocks. Guardrail enforcement, nested model selection and formal equivalence tests are incomplete. Synthetic seeds are not independent seasons.

## Paper status

### FT01

| Component | Previous | Current | Location and evidence |
|---|---|---|---|
| Stage inference | PROTOTYPE | PARTIAL | stage_fit, pheno, calibration and numerical tests |
| Response and decisions | PROTOTYPE | PARTIAL | response_belief, decisions and synthetic benchmark |
| Climate | NOT_STARTED | HISTORICALLY_EVALUATED | climate_benchmark, live gridded comparison |

Publication readiness HOLD. Independent stage, response and forecast vintages are missing.

### FT02

| Component | Previous | Current | Location and evidence |
|---|---|---|---|
| Outage inference | PROTOTYPE | PARTIAL | outage, censored survival test |
| Optimization | PROTOTYPE | SIMULATOR_EVALUATED | mpc, scenario MILP and synthetic solve |
| Water handoff | NOT_STARTED | INTEGRATION_TESTED | water_replay, daily model test |

Publication readiness HOLD. Feeder records, storage and field-coupled multistage control are missing.

### FT03

| Component | Previous | Current | Location and evidence |
|---|---|---|---|
| Allocation | PROTOTYPE | PARTIAL | collective and recourse oracle |
| Scenario optimization | NOT_STARTED | SIMULATOR_EVALUATED | fpo_milp, numerical test and synthetic solve |

Publication readiness HOLD. Consented transactions, behavior and grade-transition evidence are missing.

### FT04

| Component | Previous | Current | Location and evidence |
|---|---|---|---|
| Circuit | PROTOTYPE | SIMULATOR_EVALUATED | circuit_experiment, bounded ablation |
| Comparison | PROTOTYPE | PARTIAL | search and stress_study, finite-space benchmark |

KILL the advantage claim for the small benchmark. Independent tasks and matched full costs are missing.

## Verification

The final full Python run passed 293 tests, with 17 skipped and 3 expected failures in 56.94 s. A nondeterministic state hash caused by unordered plot permissions was fixed and regression-tested. The generated test index was refreshed. Research-only branch-enabled coverage was 79%, below the requested 85%. The focused coverage run passed 34 tests. Frontend tests passed 46 and the production build passed. Ruff passed on the research code and migrations. Research mypy passed on 47 files. The earlier baseline full-package mypy has pre-existing errors.

The real PostGIS migration and repository tests passed. An inconsistent local migration marker was reconciled by adding the missing research tables. The local stack returned healthy and ready responses after replacing stale project processes. No production database was migrated. The local demo is at http://127.0.0.1:5173.

## Execution

    .\\.venv311\\Scripts\\python.exe -m alembic upgrade head
    .\\scripts\\run_all.ps1
    .\\.venv311\\Scripts\\python.exe -m farm_twin.research.experiments.run --study FT01 --mode benchmark
    .\\.venv311\\Scripts\\python.exe -m farm_twin.research.experiments.run --study FT02 --mode benchmark
    .\\.venv311\\Scripts\\python.exe -m farm_twin.research.experiments.run --study FT03 --mode benchmark
    .\\.venv311\\Scripts\\python.exe -m farm_twin.research.experiments.run --study FT04 --mode benchmark
    .\\.venv311\\Scripts\\python.exe -m pytest -q tests
    .\\.venv311\\Scripts\\python.exe -m mypy farm_twin/research --follow-imports=silent
    .\\.venv311\\Scripts\\python.exe -m ruff check farm_twin/research
    pnpm --dir frontend build
    pnpm --dir frontend test --run

## Requirement disposition

Completed for the implemented scope: additive relational schema, historical filtering, content hashes, bounded synthetic execution, numerical kernels, live NOAA import and historical rainfall comparison, research UI integration and reproducible benchmark commands.

Partial: consent lifecycle, outcome isolation, resumability of all study types, crop inference, scenario MPC, FPO optimization, quantum budget matching, statistical protocol enforcement and frontend dashboards.

External evidence blocked: independent flowering and response records, archived forecasts, feeder and flow measurements, consented FPO transactions and independently designed stress tasks.

Technical constraints: current two-stage irrigation assumes full future scenario revelation. Dedicated database roles, full multistage optimization, GPU execution and comprehensive end-to-end performance testing remain unimplemented. No paid services were activated.

Next executable task: connect each study-specific runner to the checkpointed worker and persist protocol, predictions and evaluation artifacts with independent outcome access. Follow with multistage water-state coupling, complete dashboards and blocked transfer experiments. See progress.md for continuation state.
