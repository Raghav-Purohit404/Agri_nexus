# V8 verification

## Final checks

| Check | Result |
| --- | --- |
| Python suite with local PostGIS | 330 passed, 17 skipped, 3 expected failures, 1 deselected |
| Destructive migration rollback | NOT RUN. Excluded to preserve the existing database |
| Ruff on farm_twin, tests and tools | Passed |
| Targeted mypy | Passed for research, runtime services, Bayesian and hierarchy modules |
| Full-package mypy | Failed with 391 diagnostics |
| Frontend unit tests | 53 passed across 12 files |
| TypeScript and Vite build | Passed |
| Live read-only browser checks | 2 passed, desktop and mobile |
| PDF handoff | 2 pages rendered and visually inspected |

The full Python suite ran after the final code changes. PostGIS tests used
isolated test schemas where applicable. The generated test index was refreshed.
Focused regressions first reproduced invalid checkpoint, seed, likelihood,
chain, shrinkage and missing-secret behavior.

## Coverage snapshot

The whole-package branch run passed 327 tests with 17 skipped, 3 expected
failures and 1 deselected. It measured 73.62% of statements, 55.22% of branches
and 69.65% combined. The snapshot includes reserved HALO and legacy UI code.
It predates the final calibration and runtime guards. Coverage is a measure of
executed code, not a percentage of completed requirements.

## Unrun evidence

Independent field validation, production security review, optional emcee
sampling and HALO training remain NOT RUN. The optional learning extra and
independent evidence are not available in this environment. No scientific
promotion follows from the synthetic tests.
