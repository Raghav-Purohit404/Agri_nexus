# V5 research engineering report

## Scope and baseline
Work remained on local main at 06d521f. Existing modified and untracked files were retained. HALO was left untouched. The V4 inventory contains seven broad requirements, including one reserved HALO item. This report covers the completed increment and the outstanding programme.

## Architecture
The application connects React to FastAPI, application services, persistence and scientific kernels. Research submissions invoke the batch runner. The existing checkpoint mechanism stores local result bundles. Database leases and distributed recovery remain unfinished.

## Study workflows
FT01 connects heat exposure to a synthetic query decision and response sensitivity. Independent flowering and farmer response records remain necessary.
FT02 connects irrigation scheduling to storage and scenario MPC. Joint soil, power and channel validation remains incomplete.
FT03 connects synthetic commitments to allocation and a scenario MILP. Real financial ledgers and independent settlement evidence remain necessary.
FT04 connects synthetic stress search to circuit ablation. Budget-matched independent benchmarks and physical quantum execution have not been established.

## Climate changes
Added fixed-window rolling comparisons with separate common and all-eligible origins, regional grouping, and contiguous-history expanding, median and exponential predictors. The predictors use prior years only. No historical climate performance improvement is claimed.

## Execution evidence
Smoke and development profiles completed for all four studies with seed 20261214. Bundle paths, measured runtime, peak traced Python allocation and SHA256 hashes are recorded in synthetic_runs_v5.json. Native allocations may exceed traced Python memory. These are synthetic exploratory runs.

## Verification
Nine focused climate tests passed. Ruff passed on the changed climate modules, tests and inventory script. Frontend Vitest passed 46 tests in nine files. TypeScript and Vite production build passed. Full pytest was interrupted twice after long execution. Its final result is unknown. Database integration, coverage and mypy were not completed in this increment.

## Evidence and publication
The original inventory denominator is preserved as seven V4 entries. One additional climate requirement is separately recorded. The scoped V5 inventory now contains three verified, two implemented but unverified, four partial, one environment-blocked and one reserved HALO entry. Verification covers narrow acceptance criteria. These counts do not represent complete coverage of the requested V5 programme. External validation remains outstanding for every paper.

## Remaining engineering
Complete durable multi-study work units, fencing and recovery; independently enforced consent and outcome isolation; ingestion review and provenance; broader climate evaluations; full study workspaces; simulator differential tests and FastTwin holdouts. Expand statistical protocols and execute independent evaluations. Restore full-suite diagnostics before making release claims.

## Reproduction
Run python -m pytest tests/test_historical_experts.py tests/test_regional_history_comparison.py tests/test_climate_history_comparison.py tests/test_adaptive_climate.py -q.
Run python -m farm_twin.research.experiments.run --study FT01 --mode development --output artifacts/research/v5. Substitute FT02, FT03 or FT04 for other studies.
Run pnpm test and pnpm build from frontend. Use the existing application startup instructions in docs/HOW_TO_RUN.md.

## Architecture diagrams
Shared system
React > FastAPI > application services > research runner > kernels > result bundles
FT01
Weather and flowering uncertainty > query decision > warning loss > evaluation
FT02
Power scenarios > storage and irrigation constraints > scheduling solver > comparison
FT03
Commitments and scenarios > allocation constraints > MILP > settlement evaluation
FT04
Stress distribution > circuit and classical search > matched metrics > comparison

## Limitations
The V5 programme remains incomplete. No publication readiness or field validation is claimed. No paid resources were used. HALO remains reserved for the developer.

## Subsequent interface and worker changes
Added property previews, study charts and controls, session run history, CSV mapping and zone splitting. Added lease renewal, attempt fencing, retry delay enforcement and bounded crash retries. The live PostGIS test was skipped after connection failure. Docker access was denied. Scientific tests passed 35 cases and frontend tests passed 53 cases. The production build passed. Full-suite verification remains incomplete.
