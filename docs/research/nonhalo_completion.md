# Non-HALO engineering handoff

## Implemented

- FT01–FT04 use persistent, resumable study execution. Checkpoints and artifacts
  are hashed, cancellation is checked, and writes are fenced by the active job lease.
- Prediction and evaluation database roles can be provisioned separately. Startup
  checks reject elevated or conflicting privileges. The demo retains its local
  account unless strict role configuration is enabled. See [role setup](deployment_roles.md).
- The irrigation replay carries soil and channel state over recorded daily turns,
  including power interruptions and retained or lost water.
- The settlement MILP supports grade transitions, transport charges, financing,
  delayed receipts and optional indivisible lots. It exposes inventory and sales.
- Residual training requires identified plot-seasons and whole-season calibration
  splits. Promotion requires untouched seasons and comparison against every
  simpler baseline. FastTwin rejects out-of-range direct predictions.
- Full-package type checking passes. The original HALO internals remain reserved
  for the developer.

## Verification

The latest full Python run passed 360 tests, with 17 skipped and no expected
failures. The skips are reserved HALO benchmarks and encoder tests. Ruff passed
and mypy reported no issues in 245 source files. The earlier frontend run passed
53 cases, the production build and read-only desktop and mobile browser checks.

The reference crop engine remains the default. The experimental native engine
now passes the three Tunis wheat golden tests at their original tolerances.
Its reference boundary convention is documented in `RESULT_W2A.md`. Synthetic
study and controller tests establish software behavior only.

The [real AquaCrop benchmark](../benchmarks/d1_year_blocked_aquacrop_fasttwin_10_181.json)
ran 230 simulated plot-seasons. It evaluated 130 in-range cases across 13
held-out years and excluded five years with no in-range cases. Measured
90% interval coverage was 0.762. FastTwin remains **NOT PROMOTED**.
The sample size, coverage, range and prior-stability gates did not all pass.
The features use realized seasonal weather, so this is a hindcast benchmark.

## Work requiring inputs or operational decisions

- Supply consented independent field seasons, measured irrigation and outage
  records, crop stages, settlement transactions and response timing for field
  validation. The research results remain synthetic until those data are reviewed.
- Provide accepted parameter draws and contiguous weather for the actual large
  prior-range workload. The synthetic orchestration test does not measure this.
- Provision separate production database credentials, identity, secrets,
  monitoring and backup policies. The local demo is not a production deployment.
- The HALO owner implements M0–M7 under R16. No HALO internals were changed.

## Run locally

From the repository root in VS Code PowerShell, run

```powershell
.\scripts\run_all.ps1
```

This starts the local stack, upgrades the database and seeds demo data. Use
`python -m pytest` in the project environment for tests. See
[the run guide](../HOW_TO_RUN.md) for setup and shutdown.
