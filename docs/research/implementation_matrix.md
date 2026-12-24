# Implementation matrix

Status describes the current working tree. Tested means the indicated executable checks ran. Scientific validation requires independent evidence and remains unverified.

| Requirement | Existing foundation | Extension | Status | Evidence and dependency |
|---|---|---|---|---|
| Farm and crop simulation | `models/`, reference AquaCrop, crop library | `research/capabilities.py` reports crop limitations | Partial | Capability tests, reference regression; no new field validation |
| Time-aware evidence | Existing domain provenance and observation records | `research/contracts.py`, `store.py`, `snapshots.py`, `replay.py` | Prototype | Temporal tests, SQLite; production isolation and recovery incomplete |
| Import and external data | Existing ingestion and weather providers | `research/intake.py`, `providers.py` | Partial | JSON/CSV/XLSX staging and offline index reader; provider archives and rights remain external |
| Heat and stage inference | Existing crop and weather models | `heat.py`, `stage_fit.py`, `response.py`, `decisions.py` | Prototype | Synthetic unit tests and FT01 benchmark; independent calibration absent |
| Pump scheduling | Existing daily water balance | `irrigation.py`, `control.py` | Partial | Exhaustive six-slot comparison and bounded schedule tests; no field controller or stochastic MIP |
| FPO finance | Existing financial calculations | `collective.py`, `recourse.py` | Partial | Integer accounting and bounded two-stage oracle; grade and deadline recourse incomplete |
| Scenario search | Existing optimization and simulation | `scenarios.py`, `stress.py`, `quantum_models.py`, `search.py` | Prototype | Exact local circuits and baseline tests; no hardware execution |
| Evaluation and artifacts | Existing tests and reports | `evaluation.py`, `statistics.py`, `artifacts.py`, `reporting.py` | Partial | Blocked utilities and manifest tests; comprehensive preregistered transfer evaluation remains pending |
| Application integration | FastAPI, PostGIS queue, React | `api.py`, `api/routers.py`, `api/service.py`, `runtime_services.py`, frontend research panel | Partial | Real PostGIS job round trip and frontend build; synthetic runs only |
| Advanced inference | Reserved HALO skeleton | No HALO changes | Reserved | User owns implementation |

The research runner uses NumPy, SciPy and Pydantic already present in the core environment. The Excel reader uses the existing openpyxl dependency. No package installation was required.
