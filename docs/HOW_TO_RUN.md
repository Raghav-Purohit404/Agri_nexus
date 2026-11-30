# How To Run

Comprehensive guide to prerequisites, environment setup, database management, testing, services, and reproduction workflows for the Farm Digital Twin and HALO skeleton.

---

## Run the live local demo

From the repository root, start the complete local stack with:

```powershell
.\scripts\run_all.ps1
```

The script starts and health-checks PostGIS, applies migrations, seeds the illustrative Jodhpur demo farm, launches the authenticated API and queue worker, launches the frontend, polls readiness, prints URLs, and opens the browser. Visit http://127.0.0.1:5173. Demo role usernames are `farmer`, `adviser`, `viewer`, and `admin`; generated passwords are in the ignored `.env.local-credentials` file. Never commit or copy those passwords.

Stop API, worker, and frontend while leaving PostGIS running with:

```powershell
.\scripts\stop_all.ps1
```

Use `-StopDatabase` only to stop PostGIS too. Full limits and live status are in [RUN_NOW.md](RUN_NOW.md).

## 1. Prerequisites

- **Host OS**: Windows 10/11 (or Linux / macOS)
- **Primary Runtime**: Python 3.11 (`.venv311`)
- **Optional Runtime (HALO Extra)**: Python 3.12 (`.venv312` for optional `torch`, `sbi`, `bayesflow`)
- **Container Engine**: Docker Desktop (with WSL2 backend on Windows)
- **Node.js**: Node 20+ (for `frontend/`)
- **Git**: Git 2.40+

---

## 2. One-Time Setup

### 2.1 Python Virtual Environment
```powershell
# Create Python 3.11 virtual environment
py -3.11 -m venv .venv311

# Install repository in editable mode with development dependencies
.\.venv311\Scripts\python.exe -m pip install --upgrade pip
.\.venv311\Scripts\python.exe -m pip install -e ".[dev]"
```

### 2.2 Environment Configuration
```powershell
# Copy environment template
Copy-Item .env.example .env
```

---

## 3. Database Services (PostGIS 16)

Added in **W0-2** (`tests/test_migrations.py`, `docker-compose.yml`).
**Status**: WORKING (Verified on live container).

```powershell
# Start PostGIS container in background
docker compose up -d postgis

# Check container status and health
docker compose ps

# View PostGIS logs
docker compose logs -f postgis

# Stop PostGIS container
docker compose down
```

---

## 4. Database Migrations

Added in **W0-2** (`migrations/versions/0001_initial_schema.py`).
**Status**: WORKING.

```powershell
# Run migrations forward to latest revision
.\.venv311\Scripts\python.exe -m alembic upgrade head

# Downgrade to base schema
.\.venv311\Scripts\python.exe -m alembic downgrade base

# Run migration tests (offline SQL, live cycle, ORM divergence check)
.\.venv311\Scripts\python.exe -m pytest tests/test_migrations.py -v
```

---

## 5. Verification & Testing

Added in **T00, WH-SKELETON, W0-1, W0-3**.
**Status**: WORKING.

```powershell
# Run full pytest test suite
.\.venv311\Scripts\python.exe -m pytest

# Run linting with Ruff
.\.venv311\Scripts\python.exe -m ruff check .

# Run test index freshness check
.\.venv311\Scripts\python.exe tools/gen_test_index.py --check

# Regenerate TEST_INDEX.md
.\.venv311\Scripts\python.exe tools/gen_test_index.py

# Verify HALO stub docstrings (all 11 required sections)
.\.venv311\Scripts\python.exe tools/check_halo_docstrings.py

# Regenerate STATUS.md and PENDING.md
.\.venv311\Scripts\python.exe tools/gen_status.py
```

---

## 6. Reproduction Benchmarks (E1–E4)

Added in **W0-4** (`experiments/reproduce_*.py`).
**Status**: WORKING.

```powershell
# E1: FastTwin Emulator Benchmark
.\.venv311\Scripts\python.exe experiments/reproduce_e1_emulator.py

# E2: Data Assimilation EnKF Benchmark
.\.venv311\Scripts\python.exe experiments/reproduce_e2_assimilation.py

# E3: Hybrid Calibration Gate Benchmark
.\.venv311\Scripts\python.exe experiments/reproduce_e3_hybrid_calibration.py

# E4: Value of Information (VOI) Sampling Benchmark
.\.venv311\Scripts\python.exe experiments/reproduce_e4_voi_sampling.py

# HALO Section 6 PoC Input Sets
.\.venv311\Scripts\python.exe experiments/reproduce_halo_poc_inputs.py
```

---

## 7. Upcoming Wave Modules

| Module / Component | Task ID | Status | Expected Execution Command |
|---|---|:---:|---|
| **Personalization Domain & Zones** | W1-A | WORKING | `.\.venv311\Scripts\python.exe -m pytest tests/test_personalization.py` |
| **Plant Spacing Engine** | W1-B | WORKING | `.\.venv311\Scripts\python.exe -m pytest tests/test_spacing.py` |
| **Composed Simulation Engine** | W2-A | PARTIAL (PASS1) | `.\.venv311\Scripts\python.exe -m pytest tests/test_composed_engine.py tests/test_w2a_goldens.py` |
| **Crop Library & DSSAT Runner** | W2-B | WORKING (PASS1) | `.\.venv311\Scripts\python.exe -m pytest tests/test_crop_library.py` |
| **Data Ingestion & Sentinel-2** | W2-C | WORKING (PASS1) | `.\.venv311\Scripts\python.exe -m pytest tests/test_ingestion.py` |
| **Hydraulic Network Simulator** | W3-HYD | WORKING (PASS1) | `.\.venv311\Scripts\python.exe -m pytest tests/test_hydraulics.py` |
| **Shading & Agrivoltaic Models** | W3-SHD | WORKING (PASS1) | `.\.venv311\Scripts\python.exe -m pytest tests/test_shading.py tests/test_golden_pv.py` |
| **EnKF Assimilation Engine** | W3-ASM | WORKING (PASS1) | `.\.venv311\Scripts\python.exe -m pytest tests/test_assimilation.py` |
| **Calibration Seams & Backends** | W3-CAL | WORKING (PASS1) | `.\.venv311\Scripts\python.exe -m pytest tests/test_calibration_backends.py` |
| **Promotion Gate** | W3-GATE | WORKING (PASS1) | `.\.venv311\Scripts\python.exe -m pytest tests/test_promotion_gate.py` |
| **Spatial Soil GP / Kriging** | W3-GP | WORKING (PASS1) | `.\.venv311\Scripts\python.exe -m pytest tests/test_soil_kriging.py` |
| **FastTwin Conformal Emulator** | W3-EMU | WORKING (PASS1) | `.\.venv311\Scripts\python.exe -m pytest -p no:langsmith tests/test_emulator.py` |
| **CVaR MILP Optimizer & VOI** | W4-A | WORKING (PASS1) | `.\.venv311\Scripts\python.exe -m pytest -p no:langsmith tests/test_optimization.py` |
| **FastAPI REST Runtime & Worker** | W4-B | WORKING (PASS1) | `.\.venv311\Scripts\python.exe -m pytest -p no:langsmith tests/test_api.py` |
| **React Production Frontend** | W5-A | PASS1 (build, unit, desktop/mobile E2E and axe passed 2026-11-29) | `cd frontend && pnpm install --frozen-lockfile && pnpm run build && pnpm test && pnpm exec playwright test` |
| **Farm Coach Vernacular Workflow** | W5-B | PARTIAL (service layer and focused tests pass; production persistence/calibration incomplete) | `.\.venv311\Scripts\python.exe -m pytest tests/test_coach.py tests/test_coach_deep.py -q` |
| **Governed Agent Orchestration** | W5-C | PARTIAL (tool wrapper, approval, gates and tests; durable runtime incomplete) | `.\.venv311\Scripts\python.exe -m pytest tests/test_agents.py tests/test_agents_deep.py tests/test_dummy_agents.py -q` |
| **MLOps Registry & Leakage Tests** | W6-A | PARTIAL (7 named tests pass; stores are in-memory and pipeline training is injected) | `.\.venv311\Scripts\python.exe -m pytest tests/test_mlops.py -q` |
| **Vision Stand Counter** | W6-B | PARTIAL (five NumPy/photo/split/design tests pass; model training NOT RUN without weights) | `.\.venv311\Scripts\python.exe -m pytest tests/test_ml.py -q` |
| **Pilot Pre-registration Protocol** | W6-C | PARTIAL (five named tests pass; no field evidence is linked) | `.\.venv311\Scripts\python.exe -m pytest tests/test_pilot_protocol.py -q` |
| **Hardening & Security Audits** | W6-D | NOT STARTED | `.\.venv311\Scripts\python.exe -m pytest tests/test_hardening.py` |
| **FINAL HALO Verification** | FINAL-HALO | NOT STARTED | `.\.venv311\Scripts\python.exe tools/verify_halo_integration.py` |

## Farm Coach checks (W5-B)

**Status: PARTIAL.** The package formats service-provided values, tracks
provenance, shows demo disclosures, and includes questionnaire, evidence-only
explanations, confidence flags, PDF output, consent/export/delete and offline
queue interfaces. Consent and queue implementations are in-memory adapters; the
CVaR calibration table is intentionally empty because no source was verified.

```powershell
.\.venv311\Scripts\python.exe -m pytest tests/test_coach.py tests/test_coach_deep.py -q
.\.venv311\Scripts\python.exe -m ruff check farm_twin/coach/ tests/test_coach.py tests/test_coach_deep.py
```

Both commands were run successfully on 2026-11-29.

## MLOps checks (W6-A)

**Status: PARTIAL.** Dataset manifests are immutable and SHA-256 addressed;
feature reads are prediction-time filtered; model transitions require a
`PromotionDecision`; feedback separates weather, management and model error; and
conformal intervals require disjoint season sets. Registry/feature/learning
state is in-memory. T2/T5 need injected model services and T1 requires a caller
supplied D1 sample threshold.

```powershell
.\.venv311\Scripts\python.exe -m pytest tests/test_mlops.py -q
.\.venv311\Scripts\python.exe -m ruff check farm_twin/mlops/ tests/test_mlops.py
```

## Vision checks (W6-B)

**Status: PARTIAL.** NumPy point-density targets and integration, photo metadata
validation, field/date-blocked splits, count/emergence metrics, RGB canopy
observations with uncertainty, and design power are implemented. Model training
is **NOT RUN** because no permissive backbone weights are supplied. Canopy
estimates keep a visible `canopy_rgb_unvalidated` flag.

```powershell
.\.venv311\Scripts\python.exe -m pytest tests/test_ml.py -q
.\.venv311\Scripts\python.exe -m ruff check farm_twin/ml/ tests/test_ml.py
```

## Pilot validation checks (W6-C)

**Status: PARTIAL.** Predictions are frozen and hashed. The report supports
multiple baselines, season counts, fair ensemble CRPS, empirical PIT, interval
coverage, bias and RMSE. The pilot gate requires positive skill against all
baselines across two seasons, coverage 0.80–0.97, phenology error at most seven
days, and canopy RMSE at most 0.10. Evidence links are required, but the helper
keeps `validated=false` pending human review; no actual field evidence is linked.

```powershell
.\.venv311\Scripts\python.exe -m pytest tests/test_pilot_protocol.py -q
.\.venv311\Scripts\python.exe -m ruff check experiments/pilot_protocol.py tests/test_pilot_protocol.py
```

## Agent safety checks (W5-C)

**Status: PARTIAL.** The optional LangGraph runtime uses a dependency-free
state-machine fallback when LangGraph is absent. Tool handlers are injected from
tested services; unconfigured catalog entries return structured missing-service
errors. Approval/audit state remains process-local and needs durable DB wiring.

```powershell
.\.venv311\Scripts\python.exe -m pytest tests/test_agents.py tests/test_agents_deep.py tests/test_dummy_agents.py -q
.\.venv311\Scripts\python.exe -m ruff check farm_twin/agents/ tests/test_agents.py tests/test_agents_deep.py tests/test_dummy_agents.py
```

## Hardening and release evidence (W6-D)

**Status: PARTIAL.** Security and privacy limits are documented. Backup/restore
scripts were exercised against local PostGIS, and 100 API requests across health
and OpenAPI completed with zero failures (p50 36.5 ms, p95 137.2 ms, p99 143.8 ms).
Consent/export/delete retention and shared production controls remain incomplete.

```powershell
.\.venv311\Scripts\python.exe -m pytest tests/test_hardening.py -q
.\.venv311\Scripts\python.exe -m tools.make_sbom --output sbom.cdx.json
.\.venv311\Scripts\python.exe -m tools.licence_audit
.\.venv311\Scripts\python.exe -m tools.gen_release_notes
.\.venv311\Scripts\python.exe -m tools.load_test_api --url http://localhost:8000
```

See `docs/runbooks/` for deployment, incident response, model rollback, secret
rotation, and isolated database restore steps.

## HALO skeleton conformance (FINAL-HALO)

**Status: PARTIAL.** Contract imports and stub boundaries pass; all 77 internal
HALO functions remain intentionally unimplemented. The conformance evidence is in
`RESULT_INTEGRATION.md`.

```powershell
.\.venv311\Scripts\python.exe -m pytest tests/halo tests/test_halo_integration.py -q
.\.venv311\Scripts\python.exe -m ruff check tests/test_halo_integration.py
.\.venv311\Scripts\python.exe tools/check_halo_docstrings.py
```
