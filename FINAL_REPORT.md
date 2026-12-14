# Farm Digital Twin — Edition 1 Verification and Handoff

**Verification time:** 2026-12-13 23:57:44 +05:30 (Asia/Kolkata)

**Disposition:** PARTIAL. The application and research foundation runs locally; specified performance, coverage, field-validation, some external integrations, and production acceptance gates remain open. No scientific field validation is claimed.

## Completed work

Items 0–15 were processed in order. Items 0–10 are recorded in the earlier dated ledger entries in `docs/UPDATE_LOG.md`; items 11–15 have separate evidence entries. Work includes reference crop-engine selection, year-blocked emulator assessment, E1–E4 runners, data importers/templates, provider adapters, DSSAT boundary, responsive onboarding/planner, security/privacy controls, agent safety tests, CI/type ratchets, coverage tests, performance benchmark, non-HALO readiness seams, and final whole-project reconciliation. HALO internals remain unchanged stubs.

| Item | Disposition | Summary |
|---|---|---|
| 0 Reconcile and launch | PARTIAL | Stack healthy after removing verified stale API/frontend processes; final suite and endpoints checked. |
| 1 Reference engine | PARTIAL | AquaCrop-OSPy is default; native remains explicit experimental; fixture match is not field validation. |
| 2 Emulator | PARTIAL | Year-blocked comparison completed; D1 promotion gate failed; emulator not promoted. |
| 3 E1–E4 | PARTIAL | Manifest schemas/runners tested with labelled synthetic fixtures; real experiments not run without inputs. |
| 4 Importers | PARTIAL | Review-first CSV/XLSX foundations and templates; remaining parser/review workflows are documented. |
| 5 Providers | PARTIAL | Resilient adapters and explicit unavailable states; Agmarknet/IMD not configured; live verification limited. |
| 6 DSSAT | PARTIAL | Opt-in adapter/Compose boundary; executable smoke not run without binary. |
| 7 Product | PARTIAL | Mobile/desktop planner, offline session queue, partial Hindi i18n; current Playwright and axe checks pass. |
| 8 Security | PARTIAL | DB-backed limiter, audit/privacy, RBAC tests and upload fail-closed behavior; malware service and external audits unavailable. |
| 9 Agents | PARTIAL | Checkpoint row restart and safety tests; graph-native continuation and production LLM evaluations not proven. |
| 10 Operations | PARTIAL | CI configured, real PostGIS backup/restore and bounded API sample measured; hosted CI not run. |
| 11 Types | PARTIAL | Docker mypy baseline/ratchets recorded at 401 before item 14; fresh final result not obtained. |
| 12 Coverage | PARTIAL | Final 70%; requested 75% not reached. |
| 13 Performance | PARTIAL | Reference engine target fails at 200.26 s/100 repeated seasons; long horizon not run. |
| 14 Non-HALO seams | PARTIAL | PostGIS observations, parameter draws, EnKF/Sentinel hooks and resumable synthetic orchestration tested; real 10k simulator run not run. |
| 15 Handoff | PARTIAL | Reports and ledgers reconciled; stack running; scientific and production acceptance remains incomplete. |

## Measured verification

| Check | Result |
|---|---|
| `scripts/run_all.ps1` | Passed after clearing verified stale project port owners; services left running |
| `GET /health` | `ok` |
| `GET /ready` | `ready`; PostGIS `ok`; migration `0006_privacy_tombstones`; `aquacrop_ospy` reference engine |
| Frontend | HTTP 200; `Fieldnote · Farm plot planner` |
| Full Python 3.11 suite with coverage | **258 passed, 17 skipped, 3 xfailed** in 107.65 s |
| Whole-package statement coverage | **70%**; 9,896 statements, 2,929 missed; 75% target not met |
| Ruff | `ruff check farm_twin migrations tests tools` passed |
| Dependency consistency | `pip check`: no broken requirements |
| Docker Compose | `docker compose config --quiet` passed |
| Frontend unit tests | **46 passed** |
| Frontend production build | Passed; TypeScript check and Vite build |
| Playwright desktop/mobile | **25 passed, 1 expected desktop-only skip**; serious/critical axe findings: 0 |
| PostGIS | Real running `farm_twin_postgis` container healthy; database-dependent tests used PostGIS, not mocks |
| Heuristic secret scan | Clean; this is not a managed secret scanner |
| Runtime license audit | No GPL/AGPL/EUPL in-process entries |
| SBOM | CycloneDX refreshed with 131 installed Python components |

### Checks not run or without a current result

- Full mypy after item 14: **NOT RUN**. Local mypy's native extension was blocked by Windows Application Control; a mounted Docker attempt was stopped without producing a result. Last measured full-package Docker baseline before item 14 was 401 diagnostics; CI ratchets reflect that baseline. Hosted CI was not run.
- `pip-audit`: NOT RUN; package is unavailable in the current environment. `pip check` is dependency consistency only, not a vulnerability audit.
- Malware scanning service: NOT CONFIGURED. Uploads fail closed when scanning cannot be performed.
- DSSAT binary smoke: NOT RUN; no binary is installed.
- Agmarknet live call: NOT RUN; API key/resource configuration absent. IMD adapter: NOT RUN; registered input files and variable mapping absent.
- E1–E4 real scientific experiments: NOT RUN; required immutable field/economic inputs are absent. Synthetic fixtures test manifest validation only.
- GitHub hosted CI: NOT RUN.

## Scientific and performance evidence

- The pinned AquaCrop-OSPy 3.1.2 reference engine is the default and matches the supplied wheat fixture. This does not establish field validity or validate other crops. `aquacrop_native` remains behind an explicit experimental selection with a must-show warning.
- D1 emulator comparison used bundled Tunis climate only: 460 simulator outcomes across 19 forward held-out year blocks. Skill score 0.45964 (year-block bootstrap 95% CI 0.35156–0.57568); interval coverage 0.73421, physical-sanity and held-out-range gates failed. **Emulator NOT PROMOTED.** This is a simulator hindcast, not field evidence.
- Reference runtime: 100 repeated identical 243-day fixture calls took 200.2601 s total (2.0026 s/call; emulator not used). The 100-scenarios-under-1-second target **FAILED**. The 10-year × 50 × 5-plot workload is **NOT RUN** because no appropriate contiguous forcing and whole-property batch runner are available.
- Resumable orchestration smoke: 10,000 synthetic callback records, 8,000 inside the configured [0.1, 0.9] range, 0.547436 s orchestration time. This is not AquaCrop throughput. Actual 10,000-run prior-range simulation is **NOT RUN**; no accepted parameter-draw bundle is available.
- Plot-level soil hydraulics/chemistry, nutrient and salinity response, agrivoltaic crop response, regional placeholder crop parameters, and economics remain unvalidated or experimental. Missing plot data and prices remain missing; must-show warnings remain required.
- Model-coded, software-tested, integrated, scientifically validated, and experimentally validated remain distinct statuses. No field validation is reported.

## Remaining real inputs and blockers

- Plot survey boundaries; plot-specific soil laboratory values; on-site weather and weighed harvest observations across seasons; agronomist review of crop spacing, salinity thresholds and gypsum formula.
- Versioned, sourced tariff, mandi-price, input-cost and subsidy data before financial recommendations can be computed.
- Agmarknet credentials/resource ID, registered IMD files/variable maps, malware scanning service, deployment identity/secrets configuration and production review.
- Ten-year daily weather and an accepted prior-draw dataset for the specified workloads; higher coverage tests and reduced mypy diagnostics.
- HALO milestones M0–M7 are reserved for the developer; only non-HALO integration seams were implemented.

These inputs and pending scientific decisions are tracked in `docs/DEVELOPER_TODO.md`, `docs/PENDING.md`, and `docs/HALO_READINESS.md`.

## Textbook deliverable update — 2026-12-14 15:51 Asia/Kolkata

The two-volume textbook requested in the Codex session is complete and rendered:

- `docs/book/Farm_Twin_Vol1_System.pdf`: 180 pages (minimum 180).
- `docs/book/Farm_Twin_Vol2_HALO.pdf`: 197 pages (minimum 150).
- Total: 377 pages (minimum 330).
- Book lint passed on 25 chapters; 12 book tooling/signature tests passed; all 39 lab gates passed.
- Both PDFs have outlines and embedded fonts. A 25-page visual sample per volume was rendered; each QA report lists zero unembedded font programs. Final PDF QA artifacts and checksums are recorded under `docs/book/qa/`.
- SHA-256 — Volume 1: `b27d7f976ce8766c848b01dd27c564194e5cee07c0807f17fd504ffb554fb9f6`; Volume 2: `cbf3a71c1d25b9dfc57e9a7912bb7d7988c17fa3d4452ceaa41043107d1826a9`.
- HALO internals remain untouched. The book's inference, quantum and agrivoltaics discussions do not claim operational or experimental validation beyond the evidence stated in `docs/book/BOOK_LEDGER.md` and `docs/book/OPEN_QUESTIONS.md`.

This publishing update does not change the PARTIAL disposition of the Farm Twin application engineering report above.

## Item commit hashes

The one-commit-per-item hashes are recorded in the chat item lines and git history. This report and the final ledger reconciliation are committed as item 15. Next implementation stage is **P09 — State Engine**, subject to the outstanding acceptance blockers and the developer-owned HALO boundary.
