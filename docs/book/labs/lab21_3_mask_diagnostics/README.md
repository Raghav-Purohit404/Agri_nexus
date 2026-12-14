# Lab 21.3 — Diagnostics stratified by masking level

**Goal:** implement a generic exercise for Chapter 21, Diagnostics and release criteria. Estimated time: 60–90 minutes. Prerequisites: Python, NumPy and pytest. This toy uses synthetic data and is not a HALO implementation.

## What to create

Implement `coverage_by_mask(truth: np.ndarray, lower: np.ndarray, upper: np.ndarray, mask_fraction: np.ndarray) -> dict[float, float]` in `lab_solution.py`. Follow the input and output contracts stated by the signature and docstring in `starter.py`.

## Steps

Validate aligned finite vectors and ordered bounds; group by the supplied mask fraction; compute empirical interval coverage within each exact group; preserve the observed group keys.

## Graded hints

Hint 1: aggregate within each mask stratum.
Hint 2: coverage is the mean of `lower <= truth <= upper`.
Hint 3: validate aligned vectors; iterate unique mask levels; return observed proportions.


## Run on Windows PowerShell

From the project root: `python -m pytest -q docs/book/labs/lab21_3_mask_diagnostics/test_lab.py`. To run the private three-way gate: `python tools/book_labs_check.py lab21_3_mask_diagnostics`. Expected runtime is under two seconds on CPU.

## What the tests check

`test_lab.py` checks: Hand-computed coverage is correct for each group; invalid interval ordering and mismatched dimensions fail. The lab checker additionally confirms that the starter fails, the ignored reference passes, and a deliberate mutant fails.

## Common pitfalls

Do not use global random state, skip validation, or turn an unknown input into a plausible value. Keep a hash separate from the readable provenance. Tests here establish toy behavior only.

## Extensions

Add property-based cases and test how the contract behaves at its boundaries. Record the seed and verify behavior under a second seed. Preserve deterministic outputs for identical inputs.

## Link to HALO

Conceptual preparation for the Chapter 20 training and diagnostic contracts; these exercises do not import or implement any file under `farm_twin/halo/`.
