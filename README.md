# Farm Digital Twin

A Python scientific foundation for a hierarchical, region-independent farm digital twin, with an optional React/TypeScript plot-planner client. Source foundations span P01–P16; implementation, testing, integration, and scientific acceptance statuses are tracked separately and remain incomplete in several areas.

## Runtime

Use CPython 3.11; see [implementation status](docs/implementation_status.md) for setup and environment notes.

Launch the interactive, local demo with `python -m streamlit run farm_twin/ui/demo_app.py` after installing the pinned app dependencies. It computes a one-day ET₀ and layered soil-water transition, with optional clear-sky PV and user-input-only finance panels. All demo inputs are explicitly ESTIMATED/user-supplied assumptions; it produces no crop-yield recommendation and is not field validated. The demo does not require PostgreSQL, Docker, authentication, or provider credentials.

## Scientific scope

Domain values preserve provenance. The current science modules include ET0, soil water and pedotransfer foundations, crop-model kernels, RothC-style carbon, nutrient and salinity kernels, solar/PV calculations, agrivoltaic radiation/coupling foundations, and deterministic finance functions. Their implementation, test, integration, and scientific-validation statuses differ; see [model decisions](docs/model_decisions.md) and [verification log](docs/verification_log.md).

## Database

PostgreSQL 16 with PostGIS is configured in Docker Compose; migrations use Alembic. Apply the initial migration only after configuring a local database. This session could not launch Docker or validate the migration against a running database.

## Dependencies and license notes

Exact direct dependency pins are in `pyproject.toml`; a purpose and license inventory is in [dependency inventory](docs/dependency_inventory.md). No third-party repository source was copied into this project.

## Tests

Run `python -m pytest` from the project root after installing the `dev` extra. The Python science modules were not changed in this frontend pass; see the verification log for previously recorded results and known reference mismatches. Golden fixtures are retained unchanged; see the verification log for known unresolved reference mismatches.
# Runtime entry points

The scientific engine, domain logic, and API are Python. The optional plot-planner UI is React/TypeScript and calls a versioned API contract. Install the complete pinned Edition 1 environment
with `python -m pip install -r requirements.txt` in CPython 3.11. The editable
project metadata and optional extras are the source of truth for dependency
versions; `docs/dependency_inventory.md` records purpose and licence.

The API entry point is `farm_twin.api.runtime:app` (FastAPI/Uvicorn), and the
initial UI is `farm_twin/ui/app_spec.py` (Streamlit). The API intentionally
requires `FARM_TWIN_SERVICE_FACTORY=your_package:factory` to return a configured
`SQLApplicationService`; the factory must provide a PostgreSQL session factory,
a verified OIDC token verifier, and any enabled scientific/data adapters. The
separate worker entry point `python -m farm_twin.api.worker` requires
`FARM_TWIN_WORKER_FACTORY=your_package:factory` returning a session factory
and idempotent handlers. These contracts avoid insecure default identity and
mock simulation output. Without them, only API health/OpenAPI are available and
protected operations return an explicit unavailable response.

Docker Compose defines PostGIS, API, worker, and Streamlit containers. Apply
the Python Alembic migration explicitly after PostGIS is ready; the API does
not mutate the database schema at startup. A deployment must configure the
service factories, OIDC trust, secrets, allowed CORS origins, upload scanner,
and model/provider adapters before exposing it to users. The implementation
status and verification log distinguish code from tested, integrated, and
scientifically validated functionality.
# Interactive plot planner

The new responsive browser planner is in [`frontend/`](frontend/RESULT.md). It is a React/TypeScript presentation client; the farm science and domain logic remain in the Python application. Start the synthetic development API and Vite UI in separate terminals from `frontend/` with `pnpm mock` and `pnpm dev`. The mock uses sample geometries only and does not run scientific models or optimize a real property. Open `http://localhost:5173/?demo=sample` to see the labeled sample layout. See the result report for verification and feature limits.


## A-to-Z technical guide

The 153-page [Farm Twin A-to-Z Project Guide](output/pdf/FarmTwin_A_to_Z_Project_Guide.pdf) explains the current architecture, agricultural and statistical foundations, persistence, APIs, workflows, evidence limits, HALO design boundary, and source modules. It is an explanatory map, not a validation certificate. The reproducible generator is `tools/build_project_guide.py` and needs optional `reportlab==4.4.4` in the Python 3.11 environment; run `.venv311\Scripts\python.exe tools\build_project_guide.py` from the repository root.
