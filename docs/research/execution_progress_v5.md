# V5 progress

Local main remains at 06d521f. Existing modifications and untracked files were preserved. No commits, pushes or branch changes were made.

Added climate comparisons on shared and all eligible origins, regional grouping, and expanding, median and exponential historical predictors. Nine focused tests passed. Ruff passed on changed modules, tests and report scripts.

All four studies completed smoke and development profiles. The bundle paths, measured runtimes, traced Python memory and output hashes are in synthetic_runs_v5.json. Results are synthetic and do not establish field validity.

Frontend Vitest passed 46 tests across nine files. TypeScript and Vite production build passed. Full pytest attempts were interrupted after prolonged execution and failure indicators. Final suite status is unknown. Coverage, mypy and database integration remain unverified.

The V5 report and scoped inventory are available. The broader implementation remains incomplete. Continue using reproduction_v5.md and remaining_work_v5.md.

## Follow-up implementation

Added an interactive property overview, study selection cards, configurable synthetic run profiles, live status, result charts, session history and CSV column mapping. Zone splitting preserves geometry and supports undo. The data workspace supports JSON and CSV review.

The job worker now renews leases, checks attempt ownership before publishing, honours retry delays and limits crash retries. Database integration remains unverified because PostGIS timed out. Docker access was denied in this environment.

Verification included 35 scientific tests passed, 53 frontend tests passed, and a successful TypeScript/Vite build. A separate PostGIS fencing test skipped. The checkpoint restart test failed with a connection timeout. Full-suite completion remains unverified.

## Final local verification

PostGIS integration passed with elevated local access. The final Python suite reported 317 passed, 17 skipped, 3 expected failures and 1 deselected migration rollback test. The excluded test performs schema rollback. Research coverage reached 85.13 percent of statements and 67.30 percent of branches. Combined coverage was 80.78 percent.

Read-only live Playwright navigation passed on desktop and mobile. Frontend unit tests and the production build passed in the preceding verification. The new illustrated system handbook and research companion are in output/pdf. Their editable sources and generator are under tools.

See verification_final_v6.json for measured results and hashes. Scientific field validation and the broader research programme remain open.
