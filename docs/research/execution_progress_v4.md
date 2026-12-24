# V4 execution progress

Local main remains at 06d521f. Existing uncommitted work preserved.

Completed: inspected research runner and worker, corrected FT02 information structure with a finite-tree storage LP, integrated the FT02 smoke runner, added numerical tests and refreshed the test index. Generated the V4 report and scoped requirement inventory.

Verification: full pytest 298 passed, 17 skipped, 3 xfailed in 47.88 s. Ruff passed on changed scientific modules. FT02 smoke completed; output in the system temporary directory farm-v4-results. No new coverage or type-check result.

Remaining: unified persistent study dispatch and recovery, independently enforced outcome isolation, complete study dashboards, broader experiments and external validation. HALO reserved.

Continue with a typed study dispatcher shared by CLI and worker, then durable per-unit checkpoints and real PostGIS recovery tests. Run python -m pytest -q after changes.

## Subsequent execution

Added study_batch.py with typed bounded configurations, atomic checkpoint replacement, result hash verification and resumable whole-study repetitions. The research submission job now invokes this batch runner. All four study smoke batches executed and reopened their checkpoints successfully in the system temporary farm-v4-batches directory. Full pytest: 300 passed, 17 skipped, 3 xfailed in 165.00 seconds. Focused batch tests and Ruff passed.

The batch runner is not yet integrated into the database-backed research execution state machine. It has no distributed lease or cross-process coordination. Full study-specific frontend configuration and field evaluation remain incomplete.
