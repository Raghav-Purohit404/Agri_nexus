# V7 verification

## Results

| Check | Result |
| --- | --- |
| Python suite against local PostGIS | 322 passed, 17 skipped, 3 expected failures, 1 deselected |
| Destructive migration rollback | NOT RUN. Excluded to preserve the existing database |
| Focused PostGIS research persistence and API tests | 5 passed after final API typing edits |
| Ruff across farm_twin, tests and tools | Passed |
| Mypy for farm_twin/research | Passed, 51 source files |
| Mypy for farm_twin/api/service.py | Passed after typing edits |
| Mypy for all farm_twin | Failed with numerous diagnostics in other modules. Full cleanup remains open |
| Frontend unit tests | 53 passed across 12 files on isolated rerun |
| TypeScript and Vite production build | Passed |
| Live read-only Playwright checks | 2 passed, desktop and mobile |
| System handbook source preservation | All 377 original page content streams matched |
| Research PDF links | 11 link annotations present |

The initial full Python run found a stale generated test index. Regenerating
the index resolved the failure. A frontend test timed out during concurrent
verification and passed when rerun on its own. No test timeout or tolerance
was loosened.

The full Python run preceded final API variable-name and return-type
annotations. The focused API and persistence tests ran after those edits.
Scientific field validation remains NOT RUN because independent datasets
were unavailable.

## Reproduction

```powershell
.\.venv311\Scripts\python.exe -m pytest -q --deselect tests/test_migrations.py::test_alembic_upgrade_downgrade_postgis
.\.venv311\Scripts\python.exe -m ruff check farm_twin tests tools
.\.venv311\Scripts\python.exe -m mypy farm_twin/research --follow-imports=silent
pnpm --dir frontend test --run
pnpm --dir frontend build
pnpm --dir frontend exec playwright test tests/e2e/research-studio-readonly.spec.ts
```

The full-suite type check also runs with
`python -m mypy farm_twin --follow-imports=silent`. It currently reports
errors outside the research package. The browser check requires the local
demo stack and private demo credentials.
