# Implementation audit findings

## Scope and evidence

The static audit resolves the file paths listed in `tasks.yaml`, inspects
explicit stub functions, and maps declared modules in `status.yaml` to files.
Run `python tools/audit_implementation.py` to regenerate the report.
The ledger has 33 tasks, with 7 DONE, 11 PASS1 and 15 PARTIAL.
These are historical task labels with different scopes. They cannot establish
a percentage of code remaining. Two logical module names remain unresolved
as file paths, `farm_twin.hardening` and `farm_twin.api.privacy_controls`.
Review their associated implementation and tests before updating the ledger.

Outside HALO the explicit stub scan found the NASA POWER and IMD forecast
methods. Both intentionally reject a forecast capability that their adapters
do not provide. A missing forecast must not be fabricated from historical data.
The scan does not detect incomplete algorithms, placeholder branches or missing
integration. Those require specification-level review.

## Changes verified locally

- Research execution validates the saved synthetic prefix before continuing and
  checks the stored summary digest when reading a completed result.
- Completed synthetic executions include seed, protocol, source and working-tree
  identifiers. No prior is used in that workflow.
- API seed bounds now match the batch configuration and reject unusable seeds.
- Importance weighting rejects invalid log likelihoods. Split R-hat rejects
  nonfinite and undefined constant chains. Hierarchical shrinkage rejects
  nonfinite inputs.
- The audit tool and focused regression tests were added.

## Remaining engineering work

1. Add versioned persistent dispatch for all four studies, with checkpoint
   ownership fencing and restart tests on PostGIS. The separate bounded batch
   runner already supports all four studies. The database execution path
   currently implements synthetic heat.
2. Enforce prediction and evaluation isolation with deployment database roles.
   Test permissions using real accounts.
3. Complete field-controller coupling and settlement recourse for observed
   trajectories, grade changes, transport, credit and payment dates.
4. Review the full mypy output and reduce diagnostics module by module.
   Preserve runtime behavior and verify tests after each change.
5. Expand independent simulator and FastTwin evaluation using season-blocked
   holdouts. Collect the required inputs before claiming promotion.
6. Leave HALO internals to the developer under R16. Review deployment security,
   identity, scanning, recovery and operational monitoring with the operator.

## Verification

The whole-package coverage run measured 73.62% of statements and 55.22% of
branches, or 69.65% combined. This includes reserved HALO and legacy UI code.
The coverage run preceded the final calibration guards and is a snapshot.
The final full-package mypy check reported 391 diagnostics. The largest
previously measured groups were database repositories, native crop code,
API routes and optimization. Reproduce with
`python -m mypy farm_twin --follow-imports=silent`.
The research package and modified Bayesian module passed targeted type checks.
The local frontend passed 53 unit tests and its production build. Read-only
desktop and mobile browser checks passed. Full Python results are recorded
in `verification_v8.md`.

Independent field validation is NOT RUN. The handoff PDF lists the data,
permissions and study decisions needed from the research team.
