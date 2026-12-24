# Farm Twin Research Engineering Report V3

## Executive summary

This increment adds a causal adaptive rainfall climatology candidate and nested rolling-origin comparison. The wider V3 programme remains partial. No field validation or production promotion is claimed.

## Baseline and reconciliation

V2 recorded 293 passed, 17 skipped, 3 expected failures, 46 frontend tests and 79% research coverage. These are prior-session measurements. Inspection confirms that mpc.plan_irrigation implements a common first action and CVaR, with full scenario revelation afterward. fpo_milp implements grade transitions and delayed receipts. Earlier statements that these features were entirely missing were too broad. Multistage nonanticipativity and detailed settlement validation remain missing.

## Implementation and architecture

The existing PostGIS research repository resolves snapshots and the worker checkpoints synthetic heat cases. Study-specific dispatch for all four studies remains outstanding. The new research.adaptive_climate module runs independently on annual rainfall totals and the CLI research.experiments.adaptive_climate reads cached daily files. It does not change database schema or promote forecasts.

## Adaptive method

For each year t, expert k predicts the mean of its preceding w_k complete years. Let L_k be accumulated squared errors normalized by a scale computed from past rainfall. Set q_k proportional to exp(-eta (L_k-min L)), then w_k = (1-lambda) q_k + lambda I[k=longest]. Issue the weighted forecast before scoring the current year. Missing history resets losses. Nested evaluation chooses eta and the fixed-window comparator using earlier origins only. This implementation is suitable for small annual series, with repeated window sums and quadratic nested scoring. The shrinkage and rate grid are candidate settings.

## Historical results

The cache contains 34 annual totals per location from 1991–2024. With 30-year experts and three prior tuning origins, only 2024 is scored when first_test_year is 2021. The resulting absolute errors in mm, adaptive versus selected fixed, are approximately Coimbatore 111.68 / 86.77, Jodhpur 331.68 / 257.23, Nagpur 337.69 / 149.80, Pune 322.36 / 346.00. This is insufficient evidence for promotion. Raw response hashes and per-origin results are in results_v3/adaptive_climate.json. The source is current-vintage Open-Meteo gridded data, not archived forecasts or field measurements.

## Research architecture by study

FT01: historical climate -> causal experts -> nested selection -> evaluation. Stage and response models remain separate research kernels.

FT02: availability scenarios -> mpc.plan_irrigation -> first action -> water_replay. The future is fully revealed in recourse.

FT03: harvest and prices -> fpo_milp -> allocations and cashflows. Grade transitions and delayed receipts are implemented; independent transaction evidence is missing.

FT04: stress scenarios -> circuit_experiment and classical competitors -> discovery metrics. Matched end-to-end budgets and independent tasks remain missing.

## Verification and reproducibility

The full Python suite passed 296 tests, with 17 skipped and 3 expected failures in 131.42 seconds. The new adaptive tests passed and Ruff passed on the new modules. Frontend build and live startup were not rerun in this increment. Research coverage was not remeasured.

Run python -m pytest -q tests/test_adaptive_climate.py and python -m ruff check farm_twin/research/adaptive_climate.py farm_twin/research/experiments/adaptive_climate.py. Both passed. The local mypy invocation failed because Application Control blocked its DLL. Replay with python -m farm_twin.research.experiments.adaptive_climate --cache PATH_TO_OPEN_METEO_CACHE. Prior cache files are in the temporary farm-v2-climate directory if retained.

## Scientific verdict

FT01 HOLD for independent stage, response and forecast vintages. FT02 HOLD for multistage resource coupling and feeder evidence. FT03 HOLD for consented transactions and settlement evidence. FT04 KILL the present advantage claim until matched budgets and independent tasks support it. No publication-ready field result is established.

## Remaining work

Unified study execution, durable recovery across studies, independent outcome access, consent lifecycle, multistage water optimization, comprehensive dashboards, statistical guardrails and matched-budget experiments remain incomplete. Extend the adaptive benchmark with longer comparable records and independent forecast vintages before considering promotion. No database migrations or hardware jobs were run in this increment.
