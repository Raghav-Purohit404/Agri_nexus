# Farm Twin Research Engineering Report V4

## Executive summary

The current increment adds a finite-tree irrigation optimizer with explicit storage and history-based nonanticipativity. It is integrated into the FT02 CLI benchmark. The wider requested programme remains incomplete. No field validation or operational deployment is claimed.

## Repository state

Work began on local main at 06d521f with intentional uncommitted V2/V3 research files. No branches, commits, pushes or staging were performed. HALO and book directories were untouched.

## Architecture

Application: React -> FastAPI -> existing services -> PostGIS.

Research: CLI -> study runner -> scientific kernels -> result bundle and manifest.

The research submission job invokes study_batch, which runs shared study kernels in bounded repetitions and verifies result hashes on resume. Database-backed recovery remains incomplete.

Evidence revisions -> time-filtered snapshot -> policy. Outcome records are separate in application interfaces. Database-enforced isolation is not established.

## Defects and improvements

V2 descriptions sometimes understated the existing two-stage MPC and financial grade-transition capabilities. The former reveals complete scenarios after the first action. The new multistage kernel instead shares a decision for every common history prefix.

## FT02 mathematics

At each history node, storage after the slot equals storage before plus supply minus delivered volume divided by efficiency minus spill. Parent ending storage becomes child starting storage. Capacity bounds apply to both. Deliveries cannot exceed observed demand. The objective minimizes probability-weighted unmet litres.

Build history nodes, add conservation constraints, solve the bounded linear programme, then reconstruct scenario paths. The model assumes supply and demand are observed at slot start. It does not yet model channel startup, power constraints or soil dynamics jointly. Tests cover common history, storage balance and inconsistent observations.

## Other studies

FT01 retains stage and response research kernels and the exploratory adaptive climate experiment. FT03 retains a scenario MILP with grade transitions and delayed receipts. FT04 retains local circuit ablations and classical comparisons. All remain externally unvalidated. No quantum hardware jobs were submitted.

## Verification

The final full Python run passed 300 tests, with 17 skipped and 3 expected failures in 165.00 seconds. All four study smoke batches completed and reopened their checkpoints. Ruff passed on changed scientific modules.

Previous V3 mypy execution was blocked by Windows Application Control. No new type-check result is claimed. Frontend build, database integration and coverage were not rerun in this increment.

## Reproduction

    .\\.venv311\\Scripts\\python.exe -m pytest -q tests/test_multistage.py
    .\\.venv311\\Scripts\\python.exe -m farm_twin.research.experiments.run --study FT02 --mode smoke --output artifacts/research
    .\\scripts\\run_all.ps1

## Evidence and limitations

FT01 HOLD for independent flowering and response records. FT02 HOLD for joint resource modelling and feeder evidence. FT03 HOLD for consented settlement evidence. FT04 negative advantage claim remains unsupported. No study is field validated.

## Remaining work

Unified persistent study dispatch, resource budgets and crash recovery across studies remain incomplete. Dedicated dashboards, independent outcome isolation, comprehensive consent lifecycle, full matched-budget experiments and expanded statistical evaluation remain incomplete. Coverage and completion percentages have not been established for V4. See requirements_v4.json for scoped status.

## Resumable batch update

farm_twin.research.study_batch provides bounded repetitions, atomic checkpoint replacement and result integrity checks. The research submission API invokes the same scientific runner. Batch checkpoints are local files and do not provide distributed leases or database-backed recovery.

Run a batch using a JSON configuration containing study, mode, seed and repetitions:

    .\.venv311\Scripts\python.exe -m farm_twin.research.study_batch --config batch.json --directory artifacts/research/batch --max-units 1

Resume by repeating the command without --max-units. A changed configuration or corrupted result is rejected.
