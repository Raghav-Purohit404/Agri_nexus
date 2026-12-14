# 17 — Project history: decisions, evidence, and reproducibility

## What you will learn

A transparent timeline can orient a researcher to the evolution of architecture, but it cannot tell the reader whether the final state is correct. The section therefore pairs the generated inventory with explicit boundaries and examples of evidence that must be checked outside Git. This distinction is essential when readers use the book to plan a replication or audit.

This closing chapter of Volume 1 reads the repository history as an engineering record. You will learn why commit history is useful evidence but not a substitute for tests, how to freeze a reproducible history snapshot, what information a privacy-safe change ledger should retain, and how to interpret work tags and file statistics. The project snapshot below enumerates every commit reachable at the recorded freeze hash, oldest first, with the original commit subject, short hash, task tag where present, and file-change statistics. This is a finite snapshot: later chapter and book-publication commits are outside its boundary by design. We connect the history to the model-status ledger, golden fixtures, benchmark artifacts, and open scientific limitations. A future maintainer can regenerate the snapshot and compare it without rewriting historical evidence.

## Prerequisites

Before interpreting the list, know that a commit can include source, tests, data, generated artifacts, or documentation in one transaction. A single hash identifies the complete tree, while a short hash is only a compact reference. The manifest retains both, and the full hash is used for reproducibility. Repositories with replaced objects or shallow clones may not contain the same history.

You should be comfortable with Git commits, hashes, branches, and reproducible artifacts. A commit records a tree transition and metadata; it does not prove that the implementation works or that a scientific claim is valid. The verification log and test outputs provide separate evidence. Commit subjects and task identifiers help navigation, while immutable full hashes identify exact source states.

The history generator replaces author identities with broad role labels and retains task tags, timestamps, file paths, and summary counts. The table intentionally omits email addresses and full commit bodies. File paths may still reveal project structure; review distribution policy before publishing a repository history outside its intended audience.

## Chapter in brief

A frozen snapshot prevents a changing branch from silently altering the history presented in the book. The table contains all commits reachable at the declared point and deliberately does not include later book commits. That boundary is a reproducibility decision rather than an omission concealed from the reader. Readers should use the commit table as a navigational index and verify claims against the immutable tree and independently recorded test outputs.

A frozen commit inventory is a reproducibility aid. It records a precise HEAD boundary, enumerates all commits in chronological order, and summarizes each change without selectively showing only successful milestones. It can reveal implementation pacing, rework, and test changes, but file counts do not measure scientific quality. The accompanying status ledger remains authoritative for coded/tested/integrated/validated maturity. This snapshot contains 145 commits through `28af375c04bed9a4b00d540e2124872173ab7ee7`; the Chapter 17 commit itself is necessarily not included. The table preserves all 145 entries in the generated JSON so later reviewers can inspect the full machine-readable manifest.

## Why freeze history

A repository continues to change while a textbook is written. If a book table is regenerated on every build, page content would depend on whatever HEAD happens to be at publication time. The generator therefore records a freeze hash. Readers can check out that commit and reproduce the table exactly; later commits can be compared as a separate delta. The freeze point is explicit rather than misleadingly labeled “complete history.”

The current snapshot’s commit dates span 11 calendar dates, from 2026-11-10 through 2026-12-14 in the commit timezone. There are 57 commits with a recognized work or book-stage tag; untagged commits remain in the table. This avoids selecting only neatly labeled work. A rebase or history rewrite changes hashes and should produce a new snapshot rather than silently replacing the old one.

`docs/book/data/commits.json` is the source for the history table and records the full hash, abbreviated hash, ISO timestamp, subject, role label, file paths, file count, insertion/deletion counts, top-level paths, and changed test files. Insertions and deletions come from Git numstat and are not a semantic measure of effort. Binary files often have no textual line counts. The script uses only local Git history; it does not infer author intent or claim to have inspected external repositories.

## Reading the timeline responsibly

A cluster of model changes can indicate a concentrated implementation period but cannot establish scientific validation. A test file appearing in a commit shows that the test source changed, not that it passed. A release tag or “complete” subject is still a claim to compare with the actual tree and verification output. The correct review pairs history with code, exact test commands, fixture and benchmark hashes, open issues, and status values.

Rework is normal in scientific software. Corrections to units, equations, fixture interpretation, or status ledgers can improve reliability. Preserve meaningful corrections and their rationale. Do not rewrite history to erase a failing result or alter a commit timestamp to make a release appear older. If a reported artifact was produced from a different commit than the one named in the ledger, resolve that discrepancy before publication.

The project’s stage labels, where present, provide navigation rather than a complete ontology. A `[BOOK-chNN]` tag identifies a textbook chapter commit. Other task tags identify work streams. Untagged documentation and maintenance commits are still part of the chronology. The privacy-safe role label is deliberately coarse and should not be interpreted as authorship identity, accountability, or a legal attribution statement.

## Frozen history table

The following table is generated from the frozen commit manifest. It includes each reachable commit once. Dates are shown as the ISO timestamp recorded by Git; file count counts changed paths; additions and deletions count textual lines where Git can determine them. The table is intentionally ordered oldest to newest to show the actual sequence. Subjects may contain abbreviated context, so inspect the full commit diff at the freeze hash before relying on a change for a scientific conclusion.

| Date (Git timestamp) | Hash | Task | Subject | Files | + | − |
|---|---|---|---|---:|---:|---:|
| 2026-11-10T17:38:15+05:30 | `2b48ca2` | — | Initial commit | 1 | 1 | 0 |
| 2026-11-10T17:48:07+05:30 | `0fcaff3` | — | Initial commit: Agri Nexus Farm Digital Twin | 453 | 26303 | 0 |
| 2026-11-10T17:53:30+05:30 | `d28edc8` | — | Merge remote GitHub initialization | 1 | 4 | 0 |
| 2026-11-11T10:12:51+05:30 | `2e88d76` | — | updated UI | 28 | 2885 | 7 |
| 2026-11-23T23:03:19+05:30 | `9bd3e87` | — | [T00] Setup project mapping, spec digest, ledgers, and status tools | 16 | 14031 | 89 |
| 2026-11-23T23:29:54+05:30 | `8e737c8` | — | [WH-SKELETON] Implement empty HALO skeleton, types, protocols, config, and benchmarks | 47 | 4549 | 125 |
| 2026-11-24T14:32:25+05:30 | `c1f6130` | W0-1 | [W0-1] Fix Jodhpur solar golden fixture and implementation per D6 | 8 | 195 | 81 |
| 2026-11-24T14:39:29+05:30 | `06eac11` | — | [WH-SKELETON] Enforce HALO stub docstrings and WHAT TO CODE checklists | 20 | 1054 | 2 |
| 2026-11-24T14:48:46+05:30 | `0e885bd` | W0-2 | [W0-2] Add Alembic offline/online migration tests and record PostGIS block | 9 | 156 | 25 |
| 2026-11-24T14:59:50+05:30 | `c8bd2a4` | W0-3 | [W0-3] Add ADR 0002 React frontend, auto-generated TEST_INDEX, freshness test, tasks.ps1, Makefile, and CI workflow | 11 | 358 | 30 |
| 2026-11-24T15:14:19+05:30 | `529cc24` | W0-4 | [W0-4] Add experiment reproduction scripts E1-E4, HALO PoC inputs, runbooks, and Wave 0 acceptance results | 12 | 501 | 24 |
| 2026-11-24T19:30:13+05:30 | `b384f77` | W0-2 | [W0-2] Verify Alembic migrations and ORM divergence against live PostGIS | 13 | 449 | 98 |
| 2026-11-24T19:47:10+05:30 | `e26572f` | W1-A | [W1-A] Personalisation domain models, zone layouts, hierarchy resolution, and coupling edges | 18 | 838 | 25 |
| 2026-11-24T19:59:24+05:30 | `a3a0337` | W1-B | [W1-B] C1-C14 crop spacing taxonomy, profile library, planting grid generator, Holliday/Duncan models, and stakeout sheet | 16 | 972 | 27 |
| 2026-11-24T23:01:14+05:30 | `e7279de` | W2-A | [W2-A] Composed FarmStateEngine with R14 mass-balance ledgers and kernel verification | 11 | 490 | 34 |
| 2026-11-25T23:33:10+05:30 | `1c00192` | W2-A | [W2-A] Close W2-A golden/unit gaps (PASS1, Tunis xfail -> PASS2) | 10 | 8977 | 15 |
| 2026-11-25T23:34:52+05:30 | `f9c8976` | W2-B | [W2-B] Crop library provenance, 12 analog placeholders, DSSAT writers/cross-check (PASS1) | 10 | 398 | 72 |
| 2026-11-25T23:39:29+05:30 | `8e9a6f7` | W2-C | [W2-C] Weather wind/missing, soil report texture, Sentinel-2 sub-pixel hook (PASS1) | 12 | 273 | 22 |
| 2026-11-25T23:42:13+05:30 | `efdbaa1` | W3-HYD | [W3-HYD] Drip hydraulics: Hazen-Williams, pump kW/energy, EU/CU, power windows, dual-Kc (PASS1) | 10 | 238 | 20 |
| 2026-11-25T23:44:30+05:30 | `03bec1c` | W3-SHD | [W3-SHD] 3D shading, ray-cast oracle, Pmin=3.35m, agrivoltaic strip (PASS1) | 10 | 280 | 22 |
| 2026-11-25T23:46:09+05:30 | `f754142` | W3-ASM | [W3-ASM] EnKF with inflation, Gaspari-Cohn localisation, external ensemble (PASS1) | 10 | 225 | 21 |
| 2026-11-25T23:48:52+05:30 | `bbf77d1` | W3-CAL | [W3-CAL] CalibrationBackend Protocol, Multiplier, AbcSmc, HaloBackend fallback (PASS1) | 9 | 303 | 22 |
| 2026-11-25T23:50:22+05:30 | `36cf26f` | W3-GATE | [W3-GATE] Promotion gate LOSO, CRPS/RMSE/coverage, D1 ladder, drift rollback (PASS1) | 8 | 170 | 21 |
| 2026-11-25T23:51:41+05:30 | `c32fccb` | W3-GP | [W3-GP] Spatial soil GP/kriging with closed-form LOO-CV (PASS1) | 9 | 134 | 21 |
| 2026-11-27T11:03:08+05:30 | `468b604` | — | [STEP0] W2-A pre-emergence fix, W3 closed-form named tests, RESULT_W3.md | 10 | 89 | 8 |
| 2026-11-27T11:05:12+05:30 | `92aabcd` | W3-EMU | [W3-EMU] FastTwin LHS/GBDT conformal emulator, in_range guard + fallback (PASS1) | 10 | 261 | 23 |
| 2026-11-27T11:07:27+05:30 | `549b602` | W4-A | [W4-A] CVaR MILP golden, NPV/IRR/EMI, VOI, SobolMeasurementRanker, Ishigami (PASS1) | 11 | 178 | 23 |
| 2026-11-27T11:10:07+05:30 | `97bafb6` | W4-B | [W4-B] FastAPI RBAC, PostGIS Property/Plot CRUD, AuditRepo, PostgresJobQueue (PASS1) | 9 | 199 | 23 |
| 2026-11-27T11:11:04+05:30 | `6185bf6` | W5-A | [W5-A] Frontend README & PASS1 ledger (build/Playwright NOT RUN: no Node) | 6 | 45 | 21 |
| 2026-11-27T15:35:15+05:30 | `d38edf9` | W5-B | [W5-B] Farm Coach MVP | 5 | 212 | 0 |
| 2026-11-29T18:07:44+05:30 | `d89eb33` | — | [AUDIT] reconcile log with disk | 28 | 1248 | 171 |
| 2026-11-29T18:15:23+05:30 | `0c3914e` | W5-B | [W5-B] expand coach data contracts and utilities | 20 | 649 | 271 |
| 2026-11-29T18:26:22+05:30 | `a5d524a` | W5-C | [W5-C] add governed agent orchestration core | 22 | 788 | 194 |
| 2026-11-29T18:32:31+05:30 | `da112da` | W6-A | [W6-A] add MLOps tracking and calibration gates | 17 | 550 | 88 |
| 2026-11-29T18:36:58+05:30 | `f90678e` | W6-B | [W6-B] add field vision measurement foundations | 16 | 429 | 46 |
| 2026-11-29T18:41:02+05:30 | `c645d1c` | W6-C | [W6-C] add season-heldout pilot validation | 10 | 231 | 54 |
| 2026-11-29T18:58:36+05:30 | `54fb51d` | W6-D | [W6-D] add hardening and operational verification | 27 | 2062 | 36 |
| 2026-11-29T19:08:12+05:30 | `fe4f798` | — | [FINAL-HALO] verify skeleton integration boundaries | 10 | 129 | 23 |
| 2026-11-29T19:09:31+05:30 | `5c879b2` | — | [FINAL-REPORT] summarize audit evidence and handoff | 5 | 89 | 10 |
| 2026-11-29T19:38:15+05:30 | `b6b7cda` | W2-A | [W2-A] align HI equations and golden calendar | 6 | 175 | 28 |
| 2026-11-29T20:00:44+05:30 | `fd4e996` | W2-A | [W2-A] trace water stress and crop reference gaps | 15 | 250 | 26 |
| 2026-11-29T20:16:45+05:30 | `887ab92` | W2-A | [W2-A] add staged evaporation and fallow trace | 8 | 271 | 59 |
| 2026-11-29T20:24:30+05:30 | `6de78dd` | — | [PERSISTENCE] add PostGIS stores for mlops and coach | 14 | 702 | 15 |
| 2026-11-29T20:32:50+05:30 | `f1507ec` | W2-A | [W2-A] match early evaporation and audit daily fluxes | 7 | 50 | 20 |
| 2026-11-30T16:44:50+05:30 | `f6d31cc` | W4-B | [W4-B] add V2-10 routes and OpenAPI contracts | 12 | 270 | 41 |
| 2026-11-30T16:50:47+05:30 | `dea5242` | W3 | [W3] add named depth checks and fix GP LOO | 12 | 190 | 22 |
| 2026-11-30T17:01:49+05:30 | `a43b5e5` | W2-C | [W2-C] capture live weather provider fixtures | 7 | 115 | 0 |
| 2026-11-30T17:06:09+05:30 | `dd7509a` | W5-C | [W5-C] measure agent safety release gates | 2 | 61 | 0 |
| 2026-11-30T17:06:14+05:30 | `484ba21` | W6-D | [W6-D] test upload and rate hardening | 1 | 41 | 0 |
| 2026-11-30T17:07:11+05:30 | `359f58d` | — | [TYPES] ratchet mypy errors and clear active Ruff findings | 5 | 56 | 4 |
| 2026-11-30T17:12:53+05:30 | `06be106` | W3-GATE | [W3-GATE] require identical held-out truth values | 2 | 5 | 0 |
| 2026-11-30T17:15:05+05:30 | `e523aa5` | — | [FINAL-REPORT] reconcile task evidence and resume state | 10 | 253 | 173 |
| 2026-11-30T17:16:06+05:30 | `20939fc` | W6-D | [W6-D] test isolated PostGIS backup restore | 1 | 44 | 0 |
| 2026-11-30T17:18:16+05:30 | `7e50829` | W6-D | [W6-D] record isolated restore verification | 6 | 18 | 15 |
| 2026-11-30T17:18:56+05:30 | `89a9d5f` | W6-D | [W6-D] refresh final restore evidence | 4 | 5 | 3 |
| 2026-11-30T17:19:33+05:30 | `ce92999` | — | [FINAL-REPORT] mark W10 ledger resume complete | 2 | 2 | 1 |
| 2026-11-30T19:55:52+05:30 | `f4871ca` | — | Configure local runtime and PostGIS environment | 15 | 214 | 60 |
| 2026-11-30T19:58:09+05:30 | `5874504` | — | Mark native crop engine as experimental | 2 | 26 | 0 |
| 2026-11-30T19:59:49+05:30 | `1a75ee5` | — | Add database readiness endpoint | 2 | 61 | 1 |
| 2026-11-30T20:00:32+05:30 | `ced7013` | — | Record Iteration 3 resume checkpoint | 1 | 9 | 20 |
| 2026-11-30T20:32:58+05:30 | `3d1ef3a` | — | Seed labeled demo farm in PostGIS | 4 | 222 | 0 |
| 2026-11-30T20:37:39+05:30 | `6fa291d` | — | Assemble database-backed demo API runtime | 5 | 146 | 5 |
| 2026-11-30T20:47:25+05:30 | `e97635f` | — | Wire demo API operations and PostGIS workers | 12 | 450 | 9 |
| 2026-11-30T20:49:50+05:30 | `447bc02` | — | Add local stack run and stop scripts | 4 | 119 | 0 |
| 2026-11-30T21:01:19+05:30 | `6e1e888` | — | Connect planner frontend to live demo API | 9 | 251 | 44 |
| 2026-11-30T21:06:35+05:30 | `3c0f820` | — | Avoid redundant zone writes and fix browser rate handling | 3 | 13 | 9 |
| 2026-11-30T21:10:03+05:30 | `3cfed75` | — | Complete live planner browser checks | 1 | 4 | 3 |
| 2026-11-30T21:32:51+05:30 | `a9ce0cb` | — | Serve persisted plot detail and support Windows worker | 3 | 24 | 1 |
| 2026-11-30T21:35:59+05:30 | `c29e2d6` | — | Fix live PostGIS worker job completion | 2 | 51 | 1 |
| 2026-11-30T21:36:06+05:30 | `da27139` | — | Clean PostGIS worker test imports | 1 | 1 | 1 |
| 2026-11-30T21:39:41+05:30 | `49791ba` | — | Document and verify local demo stack | 11 | 168 | 19 |
| 2026-11-30T22:00:52+05:30 | `6097acc` | — | Add pinned AquaCrop reference engine adapter | 12 | 375 | 7 |
| 2026-11-30T22:01:48+05:30 | `d100e3d` | — | Refresh resume checkpoint after D8 adapter | 1 | 17 | 22 |
| 2026-11-30T22:13:42+05:30 | `04919b3` | — | Add real AquaCrop emulator benchmark | 3 | 204 | 2 |
| 2026-11-30T22:19:40+05:30 | `5ee9fb0` | — | Record real AquaCrop emulator benchmark | 8 | 436 | 12 |
| 2026-11-30T22:26:47+05:30 | `340f9fb` | — | Tighten Docker mypy ratchet to 317 | 5 | 14 | 9 |
| 2026-11-30T22:47:56+05:30 | `0484a22` | — | Raise core package coverage and fix scenario compare | 14 | 336 | 18 |
| 2026-11-30T23:03:19+05:30 | `09c7ad0` | — | Mark unreproducible E1-E4 results not run | 14 | 153 | 139 |
| 2026-11-30T23:08:46+05:30 | `920e4c2` | — | Compare emulator to calibrated multiplier on real seasons | 3 | 231 | 12 |
| 2026-11-30T23:16:23+05:30 | `51b7e98` | — | Record calibrated multiplier emulator comparison | 6 | 4511 | 9 |
| 2026-11-30T23:16:34+05:30 | `9647188` | — | Regenerate emulator status after D1 comparison | 2 | 4 | 4 |
| 2026-11-30T23:26:53+05:30 | `2357503` | — | Enable mobile touch drawing on plot maps | 8 | 83 | 42 |
| 2026-11-30T23:27:07+05:30 | `bcbfc88` | — | Checkpoint mobile map drawing progress | 1 | 5 | 4 |
| 2026-11-30T23:33:23+05:30 | `5302f65` | — | Add guided farm and plot setup workflow | 12 | 206 | 8 |
| 2026-11-30T23:43:25+05:30 | `ec0086d` | — | Add plot zone vertex editing and deletion | 10 | 59 | 15 |
| 2026-11-30T23:43:35+05:30 | `a1f2911` | — | Refresh plot editing browser evidence | 0 | 0 | 0 |
| 2026-12-01T00:10:44+05:30 | `64d7843` | — | Persist categorized farm document batches | 7 | 333 | 4 |
| 2026-12-01T00:15:17+05:30 | `df68066` | — | Add farm document batch UI and status docs | 21 | 263 | 33 |
| 2026-12-01T00:18:21+05:30 | `8292fff` | — | Add plot map zoom and pan controls | 2 | 27 | 6 |
| 2026-12-01T00:20:35+05:30 | `aab5fad` | — | Add map navigation and farm setup drafts | 3 | 38 | 17 |
| 2026-12-01T00:22:25+05:30 | `6cbfcf8` | — | Update map status and navigation browser check | 4 | 7 | 6 |
| 2026-12-01T00:22:49+05:30 | `edd61cb` | — | Record frontend regression results | 1 | 4 | 0 |
| 2026-12-01T00:26:21+05:30 | `fe38fd7` | — | Add persisted farm plot boundary editing | 7 | 76 | 8 |
| 2026-12-01T00:27:50+05:30 | `359cb88` | — | Generate plot edit API contract | 2 | 2 | 0 |
| 2026-12-01T00:29:35+05:30 | `8e84906` | — | Checkpoint map and plot onboarding progress | 2 | 6 | 6 |
| 2026-12-01T00:30:39+05:30 | `0a5771c` | — | Verify plot editing against live demo stack | 2 | 18 | 0 |
| 2026-12-01T00:31:01+05:30 | `1bbf445` | — | Record live plot editing evidence | 2 | 5 | 1 |
| 2026-12-01T00:33:17+05:30 | `e3fa935` | — | Preserve zone selection while panning map | 2 | 6 | 2 |
| 2026-12-01T00:37:09+05:30 | `d48a0ca` | — | Record full live browser verification | 3 | 9 | 2 |
| 2026-12-01T00:37:43+05:30 | `c157186` | — | Refresh resume checkpoint after live E2E | 2 | 5 | 5 |
| 2026-12-01T06:35:00+05:30 | `e72fba1` | — | docs: add FarmTwin A-to-Z project guide | 5 | 5672 | 0 |
| 2026-12-13T20:56:45+05:30 | `da1b3b1` | — | feat(onboarding): parse and review farm documents | 5 | 235 | 7 |
| 2026-12-13T20:56:52+05:30 | `94aa67b` | — | feat(map): capture plot boundaries with explicit CRS | 7 | 129 | 8 |
| 2026-12-13T20:56:59+05:30 | `b4f0f05` | — | feat(privacy): persist rate limits audit and deletion controls | 13 | 622 | 114 |
| 2026-12-13T20:57:07+05:30 | `4b0225c` | — | chore(quality): tighten Docker mypy ratchet and test budget | 15 | 67 | 27 |
| 2026-12-13T21:00:50+05:30 | `7baabec` | — | docs(status): reconcile measured edition one verification | 9 | 192 | 176 |
| 2026-12-13T21:31:58+05:30 | `350175d` | — | docs(status): record finish-all baseline reconciliation | 1 | 10 | 4 |
| 2026-12-13T21:39:28+05:30 | `b47f8e9` | — | fix(engine): default to reference adapter and gate native model | 18 | 178 | 32 |
| 2026-12-13T22:11:10+05:30 | `5591296` | — | feat(emulator): add year-blocked D1 promotion audit | 9 | 1773 | 107 |
| 2026-12-13T22:13:26+05:30 | `ddc0970` | — | feat(experiments): add hash-verified input manifests | 8 | 266 | 5 |
| 2026-12-13T22:16:52+05:30 | `6258688` | — | feat(ingestion): add review-first tabular importers | 13 | 184 | 2 |
| 2026-12-13T22:20:24+05:30 | `0a47e73` | — | feat(providers): add retry provenance and IMD adapter | 9 | 184 | 35 |
| 2026-12-13T22:22:08+05:30 | `643ff48` | — | feat(dssat): add opt-in availability smoke profile | 8 | 47 | 6 |
| 2026-12-13T22:29:42+05:30 | `140182e` | — | feat(frontend): add session offline queue and Hindi toggle | 12 | 188 | 18 |
| 2026-12-13T22:36:41+05:30 | `941d733` | — | feat(security): fail closed on scans and record supply chain | 13 | 1967 | 16 |
| 2026-12-13T22:40:09+05:30 | `8593e4e` | — | test(agents): verify checkpoint restart and injection refusal | 7 | 83 | 11 |
| 2026-12-13T22:45:41+05:30 | `3d21c50` | — | ops(ci): add browser checks and verify backup recovery | 10 | 110 | 11 |
| 2026-12-13T23:09:44+05:30 | `0e5ffb3` | — | chore(types): ratchet measured mypy baselines | 5 | 23 | 9 |
| 2026-12-13T23:24:23+05:30 | `dcdf347` | — | test(coverage): exercise finance state and uncertainty seams | 8 | 308 | 16 |
| 2026-12-13T23:30:52+05:30 | `63fb9fe` | — | perf(benchmark): measure reference crop runtime | 6 | 174 | 10 |
| 2026-12-13T23:56:31+05:30 | `86199d9` | — | Implement non-HALO uncertainty and resume seams | 10 | 579 | 3 |
| 2026-12-13T23:58:39+05:30 | `06d521f` | — | docs(release): reconcile edition one evidence and handoff | 11 | 177 | 82 |
| 2026-12-14T11:13:16+05:30 | `7b3f903` | — | docs(book): establish publishing and lab pipeline | 43 | 52740 | 0 |
| 2026-12-14T11:13:17+05:30 | `5e4cc14` | BOOK-ch01 | [BOOK-ch01] Project overview | 3 | 210 | 0 |
| 2026-12-14T11:16:28+05:30 | `ff8e86c` | BOOK-ch02 | [BOOK-ch02] Architecture and boundaries | 3 | 196 | 15 |
| 2026-12-14T11:17:07+05:30 | `a5bb27c` | — | docs(book): record verified chapter checkpoints | 1 | 2 | 2 |
| 2026-12-14T11:22:08+05:30 | `12bf175` | BOOK-ch03 | [BOOK-ch03] Crop growth primer | 5 | 202 | 20 |
| 2026-12-14T11:25:19+05:30 | `09686ad` | BOOK-ch04 | [BOOK-ch04] Crop engine daily transition | 2 | 171 | 12 |
| 2026-12-14T11:28:15+05:30 | `39fcca1` | BOOK-ch05 | [BOOK-ch05] Provenance and evidence | 3 | 181 | 13 |
| 2026-12-14T11:29:30+05:30 | `b1cdee6` | — | docs(book): checkpoint chapters one through five | 2 | 41 | 2 |
| 2026-12-14T11:29:59+05:30 | `bd3aa56` | — | docs(book): correct chapter ledger and resume point | 1 | 11 | 12 |
| 2026-12-14T11:30:21+05:30 | `ddf121a` | — | docs(book): distinguish chapter pages from front matter | 1 | 1 | 1 |
| 2026-12-14T12:34:36+05:30 | `c762596` | BOOK-ch06 | [BOOK-ch06] Uncertainty and risk | 11 | 273 | 14 |
| 2026-12-14T12:38:45+05:30 | `44da9db` | BOOK-ch07 | [BOOK-ch07] Calibration and promotion | 6 | 216 | 13 |
| 2026-12-14T12:43:14+05:30 | `369fbf0` | BOOK-ch08 | [BOOK-ch08] Ensemble state assimilation | 11 | 240 | 14 |
| 2026-12-14T13:21:56+05:30 | `02623eb` | BOOK-ch09 | [BOOK-ch09] FastTwin emulator | 10 | 284 | 0 |
| 2026-12-14T13:27:20+05:30 | `d7f98c0` | BOOK-ch10 | [BOOK-ch10] Evaluation protocols | 10 | 276 | 0 |
| 2026-12-14T13:33:01+05:30 | `61d254a` | BOOK-ch11 | [BOOK-ch11] Decision analysis under uncertainty | 10 | 282 | 0 |
| 2026-12-14T13:33:40+05:30 | `56eb2e9` | — | docs(book): checkpoint chapters through decision analysis | 1 | 24 | 19 |
| 2026-12-14T13:36:51+05:30 | `87acafd` | BOOK-ch12 | [BOOK-ch12] Backend API architecture | 2 | 228 | 0 |
| 2026-12-14T13:42:52+05:30 | `32a148f` | — | docs(book): fix source listing alignment | 2 | 10 | 1 |
| 2026-12-14T13:43:01+05:30 | `a9048ea` | BOOK-ch13 | [BOOK-ch13] Farm client UX | 2 | 229 | 0 |
| 2026-12-14T13:45:27+05:30 | `b696426` | BOOK-ch14 | [BOOK-ch14] Governed farm agents | 2 | 220 | 0 |
| 2026-12-14T13:50:35+05:30 | `7df9629` | BOOK-ch15 | [BOOK-ch15] MLOps and remote sensing | 2 | 225 | 0 |
| 2026-12-14T13:52:34+05:30 | `28af375` | BOOK-ch16 | [BOOK-ch16] Verification and release evidence | 2 | 230 | 0 |

## History and scientific evidence

Scientific claims need more than provenance of code. A crop model change should link to its equation decision, fixture, divergence analysis, and test result. A field-model change should also link to data provenance, split design, calibration, and validation cohort. The commit tree is one component in that chain. A reproducible artifact should record the code hash, model and parameter versions, data hash, simulator version, random seed, and evaluation method.

The book’s current benchmark discussion preserves NOT PROMOTED decisions where gates failed. A later commit that fixes a gate should not retroactively make an earlier result pass. Keep old run artifacts and add a new dated result. A new promotion requires a fresh, fully specified evaluation under the declared gate, with any field validation labeled separately from simulator-based evidence.

Likewise, commit count is not a proxy for project completeness. The implementation has remaining experiments, provider configuration, real pilot evidence, and unresolved validation requirements. These appear in the developer action list and evidence ledger. The history helps identify when code was added; it cannot produce missing field outcomes, consent, market prices, or scientific sign-off.

## Alternatives and trade-offs

For a long history, a generated table is more reliable than hand-curated chronology, but can be dense. A narrative can highlight major design transitions yet risks selective emphasis. Keep both: the machine-generated inventory supplies completeness, while concise prose identifies themes and caveats without replacing the source record.

| History view | Strength | Limitation |
|---|---|---|
| Full commit table | Complete chronological inventory at a fixed hash | Dense and not a quality metric |
| Release summaries | Readable milestone overview | Can omit intermediate failures or rework |
| Diff statistics | Quick view of file and line changes | Poor measure of scientific significance |
| Task-tag index | Easy navigation to work streams | Untagged work still matters |
| Evidence ledger | Explicit maturity and verification | Requires disciplined updates |

Use the full table for completeness, a narrative summary for orientation, and the evidence ledger for current status. A commit timeline alone would be difficult to read, while a curated summary alone could conceal what was excluded. The two forms should link to one immutable snapshot.

## Limitations and unresolved questions

Git commit dates may come from a configured local clock and are not independently verified timestamps. File statistics count textual changes mechanically and can be affected by renames or generated files. The repository snapshot is local and does not prove that a remote branch contains the same objects or that collaborators have no uncommitted work elsewhere.

The table describes only the repository reachable from one local Git HEAD. It does not include uncommitted work, unpushed remotes, deleted unreachable objects, or work in other repositories. The frozen hash is the boundary. Role labels are generated from commit metadata heuristics and may be imperfect. File-count and line-count statistics are mechanically generated but do not assess correctness, scope, or intent.

Git history may contain paths or subjects that should not be distributed publicly. The local snapshot omits full author identity, but path names can still contain sensitive information in some projects. Review privacy before sharing the generated JSON or PDF. Do not add secrets, raw farmer documents, or personal geolocation records to the book artifact.

## Build-yourself exercise

Check that every abbreviated hash resolves uniquely inside the frozen repository and that the JSON has the same commit count as the Markdown table. If a date or subject is escaped for Markdown, verify that the machine-readable JSON remains the unmodified source. Record a new snapshot as a separate artifact when repository history is intentionally rewritten.

Run `python tools/book_gitlog.py` and compare its freeze hash and commit count with the manifest at `docs/book/data/commits.json`. Confirm the table row count equals the manifest count and that oldest/newest hashes match. Make a new documentation commit, regenerate into a temporary output, and explain why the new freeze hash and count differ. Keep the published snapshot immutable unless a deliberate new edition is prepared.

Next, choose a model-related commit and trace its changed source files to a test, fixture, verification-log entry, and model-decision status. If one link is absent, record the evidence gap rather than inferring completion from the commit subject. This exercise demonstrates how history supports review but does not replace reproducibility or scientific validation.

## Common mistakes

Do not infer a complete implementation from a large source diff. A new module may lack tests, integration, documentation, or scientifically valid inputs. Similarly, a one-line correction can repair a consequential unit error. Review the actual patch and its evidence rather than ranking commits by size or subject wording.

- Treating a commit subject as proof that its stated task passed.
- Publishing only successful commits and omitting fixes or failures.
- Regenerating a frozen table without changing its stated freeze hash.
- Interpreting insertion counts as model quality or engineering effort.
- Treating task tags as a complete list of all work.
- Assuming author-role labels are a verified identity attribution.
- Confusing a test file change with a passing test execution.
- Overwriting older benchmark artifacts after a code change.
- Publishing sensitive file paths or raw farm data in history artifacts.
- Equating many commits with a validated digital twin.

A further mistake is comparing the current working tree to an old snapshot while ignoring uncommitted files. Before regenerating evidence, inspect `git status`, commit or explicitly exclude strays, and state the comparison boundary. The same principle applies to PDF artifacts: a file must be built from the source commit that the ledger names.

## Key takeaways

A useful release history is linked to a stable tree and a set of reproducible artifacts. It lets another researcher check what changed and when, while the model ledger states what evidence supports the current status. Keeping these records consistent reduces ambiguity when the system is handed to another team.

- A frozen hash makes a history table reproducible and defines exactly what it includes.
- This inventory contains every commit reachable at the declared freeze point, not later publication commits.
- Commit metadata and diff counts help navigate changes but do not prove tests or scientific validity.
- Pair history with source, test outputs, golden artifacts, model decisions, and the verification ledger.
- Preserve failed and superseded evidence instead of rewriting the past.
- Keep sensitive data and identifying metadata out of publication artifacts.

Volume 1 has established the farm domain, model and software foundations, decision interfaces, and evidence rules. Volume 2 proceeds to advanced research models and methods. HALO internals remain a developer-owned implementation boundary throughout the book.

## Study questions

1. What is the role of the history freeze hash?
2. Why does Chapter 17 exclude its own commit from the frozen snapshot?
3. What does a changed test file prove, and what does it not prove?
4. What do insertion and deletion counts measure?
5. Why retain untagged commits in the inventory?
6. How does the evidence ledger complement commit history?
7. Why should benchmark artifacts be immutable?
8. What is the privacy limitation of omitting author names but keeping paths?
9. How can a reviewer trace a model change to scientific evidence?
10. Why is commit count not a project-completion metric?

Answers appear in Appendix E1. Volume 2 takes up hierarchical inference, emulation, uncertainty, experimental design, and advanced research directions.

## Source notes

The table uses ISO timestamps with the timezone encoded in each timestamp. It lists task identifier when the subject or body includes a recognized tag. Untagged work is retained and labeled with an em dash. The privacy-safe generator uses role labels internally, while the rendered compact table omits authors entirely.

The generated manifest is `docs/book/data/commits.json`, created by `tools/book_gitlog.py`. Its frozen HEAD is `28af375c04bed9a4b00d540e2124872173ab7ee7` and it contains 145 commits. The inventory is based on local Git history and sanitizes author identities into role labels. Full diffs are available only by inspecting the local repository at the referenced commit.

Treat generated JSON as the machine-readable record and the PDF table as its human-readable rendering. This helps distinguish a layout truncation from missing history data. The table’s count and dates were computed from the manifest at build preparation. They should not be manually edited. If the frozen commit changes, rerun the generator and update the explanation and final table together. No external repository history is included or represented as inspected.

## Further reading

For a code review, compare the parent and child trees rather than reading the subject alone. Inspect tests added and deleted, fixture changes, and configuration adjustments. For a scientific review, trace the relevant output artifact and its assumptions. Both reviews matter because implementation intent and experimental evidence can diverge.

Read Git’s documentation on object IDs, commit ancestry, and revision ranges, then inspect the project’s `docs/verification_log.md`, `docs/model_decisions.md`, and book ledger. For reproducible research, compare code-history provenance with data and environment manifests. A durable software artifact is only one part of a reproducible result.

Before publication, verify the table has 145 rows, check the frozen commit is an ancestor of the current publication commit, and compare the data-manifest hash. Preserve both the history JSON and final PDF. Any later correction should be a new snapshot with a clear relationship to the earlier one rather than an untraceable edit.

