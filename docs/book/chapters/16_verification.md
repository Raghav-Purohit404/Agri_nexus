# 16 — Verification: software tests and scientific evidence

## What you will learn

Add an evidence statement beside every check: input, expected behavior, output, and boundary of the claim. This prevents later readers from interpreting a narrow test as a broader scientific conclusion.

This chapter provides a verification framework for the digital twin. You will separate unit, property-based, integration, contract, golden, regression, and field-validation evidence; build a test pyramid that respects the scientific and database boundaries; and interpret a failure without weakening a tolerance. We discuss unit conversions, mass balance, provenance, deterministic random generators, real PostGIS integration, season-blocked validation, performance tests, and experiment artifacts. A passing test supports a specific claim about a specific fixture and code version; it does not automatically validate a model for a new crop, region, or farm. We also introduce failure triage, test ownership, CI gates, reproducible build metadata, and a module-level four-state ledger. The chapter closes with a release checklist that distinguishes code on disk from tested, integrated, or scientifically validated behavior.

## Prerequisites

Preserve domain-specific invariants when generating test cases. A random soil hydraulic tuple may be numerically finite but physically impossible, so strategies should generate valid combinations and deliberately invalid examples separately.

The earlier chapters introduced domain models, crop and water processes, soil and solar modules, data provenance, APIs, and evaluation. Tests need stable contracts: explicit units, boundary conditions, missing-data semantics, and error types. Before adding a test, state the claim it will check and the evidence it can provide. A property-based assertion such as “soil water remains within physical bounds” tests an invariant; a golden comparison checks agreement with a named reference; neither proves that all parameters represent an individual plot.

A scientific test should be independent enough to detect implementation errors. Hand calculations, conservation laws, external reference outputs, and field observations serve different purposes. Do not copy the implementation equation into the expected result and call that an independent oracle.

## Chapter in brief

A verification matrix should be reviewed before release by someone who was not the sole implementer of every check. Independent review can reveal when a fixture is circular, when a skipped integration test is being described too strongly, or when a unit test does not exercise the failure branch it claims to protect. Record review comments and their disposition.

Verification reports should be generated from executed commands and artifacts where possible. Manual status edits can drift from the tree; automated summaries should link each claim to its evidence and retain NOT RUN distinctly.

Trustworthy verification combines fast pure-kernel tests, database and API integration against real dependencies, contract tests, golden references, blocked predictive evaluation, and field studies. Each layer answers a different question. Critical equations need hand-checkable cases and balance constraints with specified tolerances. Randomized tests use explicit NumPy generators and recorded seeds. Golden fixtures are immutable and tied to the reference version; tolerances are not loosened to hide divergence. Database tests use actual PostgreSQL/PostGIS when spatial or transactional behavior is under claim. Validation status stays separate from implementation status, and failures are investigated in units, initial state, boundary conditions, or code before being classified as known issues.

## Test layers and what they establish

A unit test exercises a small function with controlled inputs. It is fast and useful for validation rules, unit conversion, formula terms, and edge cases. Property-based tests generate many valid and invalid cases to probe invariants such as nonnegative fluxes, bounded probabilities, conservation within tolerance, or deterministic output for the same seed. They do not guarantee correctness outside the generated domain, so strategies must encode meaningful ranges and boundary cases.

A component test checks interactions within one module. An integration test checks actual connections among services, persistence, external queues, or geospatial libraries. Contract tests check that API request and response schemas retain expected meaning. End-to-end tests exercise a user workflow in a browser. A golden test checks a known reference artifact and must pin its source, code, package, inputs, and tolerance. A field validation study compares predictions with independently measured outcomes across an appropriate population and blocked split.

These layers should not be collapsed into one green checkmark. For example, a crop engine golden test against AquaCrop establishes reproduction for its fixture and configuration. It does not validate a new crop, a saline soil response, or Jodhpur yield. A passing PostGIS test establishes a geometry persistence or query behavior, not the correctness of an irrigation recommendation. Each report must identify the layer.

## Scientific oracles and tolerances

For a water balance, compute the residual from all explicit fluxes and storage changes using consistent units. The project’s season tolerance is 0.5 mm. If a test fails, inspect rainfall partition, irrigation timing, runoff, drainage, capillary rise, evaporation, transpiration, initial storage, and rounding. Do not increase the threshold because accumulated error is inconvenient. For salt, nitrogen, and carbon balances, use the documented 1 kg/ha, 0.5 kg/ha, and relative 1e-9 tolerances respectively. Balance tolerances are model contracts, not a general excuse to assert that a process is empirically accurate.

For crop growth, inspect the first divergent variable and day before reviewing terminal yield. Compare units, phenology stage transitions, rooting depth, water-stress factors, and initial conditions in order. A final yield may be close because errors cancel. Conversely, an early discrepancy can magnify over time even when one daily value looks small. Golden fixtures should preserve daily trajectories when the reference supports them.

Use hand-calculated cases for critical equations. For example, a two-step bucket balance can expose a sign error in drainage more directly than an opaque multi-season golden mismatch. Include degenerate cases: no rainfall, zero demand, storage at field capacity, saturated storage, missing inputs, and invalid parameter ranges. Boundary cases should assert the documented error or fallback, not arbitrary clipping.

## Reproducibility and randomized computation

Pin the numerical libraries and operating environment because floating-point and solver behavior can vary. When bitwise reproducibility is not realistic, define the scientifically justified comparison metric and tolerance in advance.

Every stochastic kernel receives an explicit `numpy.random.Generator` or reproducible seed. Never rely on a global random seed that another test can mutate. Record seed, bit generator where relevant, input hash, code commit, model version, parameter version, dependency lock, and platform metadata in a run artifact. For parallel workflows, define how child streams are derived; reusing one stream across workers may create correlated samples or nondeterministic ordering.

A fixture should be small enough to inspect but rich enough to detect important behavior. Store units, provenance, missing-value sentinels, reference engine/version, and expected tolerances alongside it. Do not overwrite a historical result with a newly generated file. If a verified reference is updated, preserve old and new hashes and describe the scientific reason for changing the oracle.

## Database, GIS, and API integration

Include migration upgrade and rollback paths, coordinate axis ordering, invalid polygon cases, and transaction conflicts. A geometry can be valid in one CRS and incorrect in another, so assert both metadata and transformed coordinates.

Persistence tests that claim PostgreSQL or PostGIS support must run against that service. A SQLite substitute can differ in geometry types, constraints, transactions, isolation, and spatial functions. Use a disposable test database with migration setup and teardown. Test tenant isolation, append-only observation behavior, document retention states, idempotency constraints, approval token single-use, geometry validation, CRS transformation, and spatial queries. Never mock the database when the test is presented as real persistence validation.

API tests should check authentication and resource-level authorization separately. Validate missing, imported, measured, estimated, and predicted source states at each endpoint. Upload tests include maximum size, content sniffing, and parser review state. Long-job tests cover persisted queue state, retry behavior, duplicate requests, worker interruption, and result provenance. Browser tests check keyboard accessibility, localization, offline conflicts, and map geometry—not only that the home screen renders.

## CI, coverage, and performance

A local test that depends on an accidentally running database can pass for the wrong reason. CI should provision a clean service, apply migrations, report readiness, and tear down its isolated resources after the run.

A useful CI sequence runs formatting/lint, type checking, pure tests, integration tests with real service containers, frontend build, browser tests, dependency and license checks, and artifact checks. Parallelize independent test groups only when their database or file fixtures are isolated. Failures should include enough context to reproduce locally. Coverage is a diagnostic measure, not a quality proxy; add meaningful assertions for high-risk branches instead of empty tests that execute lines.

Performance tests name hardware, package versions, warm-up, input size, cache state, and included work. The project targets such as 100 scenarios for one season under one second or a larger multi-year batch under a stated limit must be measured with the actual engine and clear timing scope. Do not substitute emulator latency while reporting simulator time. A speed ratio should say whether training and data generation were excluded.

## Failure triage

When a test fails, first reproduce it from a clean environment and capture exact versions and inputs. Identify the earliest failing invariant rather than modifying multiple layers at once. Check units, sign conventions, initial conditions, missing-value rules, solver state, random seed, and fixture provenance. Compare an independent hand calculation where possible. Inspect the first divergent daily state for dynamic models. If a defect is confirmed, repair the implementation and add a regression test that would have failed before the fix.

If an external dependency or real evidence is unavailable, record the command and reason as NOT RUN. Do not turn a skipped run into a pass. After two documented diagnosis attempts, a strict expected failure may be appropriate if the project’s test policy allows it; the reason and open issue must be explicit. A non-strict xfail can conceal a passing test and should not be used to make CI appear green.

## Status ladder and release evidence

The evidence ledger should identify who reviewed validation, which population it covers, and what limitations remain. A status transition is an auditable decision; it is not a reward for completing a checklist.

For every module, track four levels: coded, tested, integrated, validated. “Coded” means implementation exists. “Tested” means named tests actually ran and passed. “Integrated” means its real cross-module or service contract has been exercised. “Validated” requires evidence appropriate to the scientific claim, such as an external reference or field dataset. These levels are cumulative only when evidence exists; a module cannot be marked validated because it has many unit tests.

A release report lists commit, build environment, migrations, dependency lock, test commands and counts, skipped tests with reasons, golden results, database container status, visual QA, known experimental components, and page/artifact hashes where applicable. Include failed tests as failures until repaired or explicitly classified under policy. The report itself is versioned so it can be compared with the code tree it describes.

## Alternatives and trade-offs

Golden fixtures are compact and stable but can freeze a single operating point. Property-based tests cover wider input regions but need strong invariants. Use both, and add independent reference data when the scientific question requires it.

| Verification evidence | Main question answered | Does not establish |
|---|---|---|
| Unit/property tests | Does a function satisfy its local contract? | Field accuracy |
| Golden reference | Does output match this pinned reference case? | New crop or region validity |
| Real PostGIS integration | Do persistence and spatial operations work here? | Scientific validity |
| Season/field blocked test | Does predictive performance transfer under this split? | Causality or future regime certainty |
| Prospective field study | Does a frozen prediction align with new outcomes? | Intervention effect without causal design |

The right verification mix follows risk and claim. Pure equations deserve extensive fast tests; database migrations deserve disposable integration databases; recommendations deserve end-to-end authorization and safety checks; crop validity requires appropriate external evidence. One layer cannot substitute for the others merely because it is easier to run.

## Limitations and unresolved questions

No finite test suite can prove a complex scientific model correct for every farm. Validation is bounded by tested crops, soils, climate, management, and measurement design. State those bounds wherever the output is consumed.

Coverage depends on test design and can be inflated by vacuous assertions or unrepresentative branches. Property-based testing explores generated cases but may miss a rare physical corner. Golden outputs can preserve a bug if the reference itself is wrong or the fixture is not independent. External scientific validation can also be biased by the sampling frame or measurement error. Record the provenance and limitation of each oracle.

Some tests require a database container, external provider key, browser, or scientific executable. Their absence is a blocker for the claim, not an excuse to mock a different system and keep the same label. A project may still make progress with independently testable layers while recording the exact unavailable command and follow-up requirement.

## Build-yourself exercise

Save a short report containing the command, environment, exit code, test count, skipped count, fixture hash, and resulting artifact. Have a second reviewer independently verify the equation and the boundary conditions rather than only reviewing the code diff.

Choose a water-balance equation and write a hand-worked test with explicit initial storage, rainfall, irrigation, ET, runoff, drainage, and final storage. Verify the residual in millimetres and assert the specified seasonal tolerance. Add property-based tests for physical bounds and a missing-input case. Then run the test against the real service and record the command, version, and result.

For a crop golden failure, build a table of the first divergent day and state variables, units, reference values, and current values. Trace the divergence to an equation or input. Do not change the fixture or tolerance until an independent scientific reason supports the change. The exercise is complete only when the report distinguishes the repaired code test from empirical model validation.

## Common mistakes

Beware test-order dependence: a global seed, shared fixture mutation, or cached database state can make results vary with execution order. Run key tests in isolation and as part of the full suite to detect hidden coupling.

- Equating unit-tested code with scientifically validated code.
- Copying the implementation equation into the expected result as the only oracle.
- Loosening tolerances rather than investigating the earliest divergence.
- Using global random state and order-dependent tests.
- Replacing PostGIS with SQLite while claiming spatial integration.
- Counting skipped or xfailed tests as passes without explanation.
- Reporting coverage without test quality or package context.
- Overwriting historical golden artifacts in place.
- Reporting simulator and emulator timing as the same measure.
- Letting a model status page disagree with the tests and artifacts on disk.

A subtle mistake is validating only terminal outputs. In a crop model, multiple wrong intermediate states can cancel by harvest. In a spatial workflow, an area can look plausible despite a CRS mistake on a small polygon. Examine intermediate states and invariant residuals, not only a final number that happens to fit.

## Key takeaways

The status ledger also helps allocate future research effort. A component can be coded and tested yet remain unvalidated because suitable field observations do not exist. That is an evidence gap to communicate and address through research design, not a software defect to conceal with a stronger status label.

Verification is continuous. Every model change, dependency change, or input-schema change can invalidate prior evidence. Rerun the relevant gate and preserve the prior result so the change history remains scientifically interpretable.

- Every test or study supports a specific, limited claim.
- Use independent oracles, hand calculations, physical invariants, and immutable reference artifacts.
- Preserve units, boundary conditions, explicit random generators, and reproducibility metadata.
- Run spatial and transactional claims against real PostgreSQL/PostGIS.
- Diagnose the first scientific divergence; do not relax tolerances to conceal it.
- Track coded, tested, integrated, and validated as separate evidence levels.
- Report unrun dependencies and unavailable data as NOT RUN, with exact reasons.

A green build is useful only when the checks are meaningful and the report says what they prove. Reproducibility makes later corrections possible because it preserves what was known, which code produced it, and which evidence remains missing.

## Study questions

1. What does a golden crop fixture validate, and what remains unvalidated?
2. Why is a hand-calculated oracle valuable for a critical equation?
3. What are the project’s mass-balance tolerance levels?
4. Why should spatial integration use actual PostGIS?
5. What metadata are needed to reproduce a randomized simulation?
6. How can property-based tests help with physical constraints?
7. Why is coverage not a substitute for meaningful tests?
8. What evidence is required to move a module from integrated to validated?
9. How should an unavailable external executable be reported?
10. Why should a daily trajectory be inspected when only harvest yield fails?

Answers appear in Appendix E1. Chapter 17 closes Volume 1 by tracing the implementation history and evidence trail.

## Source notes

When using external data as an oracle, preserve the license, download date, source URL or archive identifier, transformation steps, and any known measurement error. A reference dataset that cannot be redistributed may still be represented by a hash and a documented access procedure, subject to its terms.

Tests and fixtures are source-controlled artifacts and should be reviewed like implementation. A golden-file change requires a documented reason, author, reference source, and before/after comparison. Never update expected results as a convenience after a failure.

The project specifications define mass-balance tolerances and the four module maturity levels. Golden crop and Jodhpur solar fixtures live under `tests/golden/`; test commands and actual results are recorded in the verification log and implementation status. This chapter does not assert current whole-suite status. Run the exact commands against the current checkout before claiming a release is fully verified.

Project rule R15 requires real database integration for PostGIS claims. Rule R10 prohibits reporting tests that were not run, and R3 distinguishes coding, testing, integration, and validation. The test and reference artifact formats are part of the reproducibility contract and should be updated only through reviewed, hash-recorded changes.

## Further reading

Researchers should preserve negative results and known failures, since they explain why a model or parameter set was not promoted. A reproducibility package that includes only successful outputs creates selection bias. Archive failed run metadata and concise diagnostics while protecting secrets and sensitive raw data.

Link the evidence matrix to the specific module and commit, not only to a general README. This allows a future maintainer to reproduce one claim without rerunning unrelated tasks and makes missing validation evidence explicit at handoff.

Read pytest and Hypothesis guidance for parametrization and generated invariants, SQLAlchemy and PostGIS test-container practices, and the project’s scientific fidelity matrix. Compare model validation standards in the relevant crop and soil literature. A unit test can detect a code regression, while a field trial addresses a population-level claim; both are valuable but answer different questions.

For the final system release, assemble an evidence matrix that maps every requirement to its source, implementation module, test command, result artifact, status, and limitation. Leave unavailable evidence visibly open. That matrix is more informative than a single badge and creates an actionable handoff for researchers collecting the missing field data.
