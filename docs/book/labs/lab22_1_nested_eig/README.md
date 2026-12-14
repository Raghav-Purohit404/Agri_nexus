# Lab 22.1 — Nested Monte Carlo expected information gain

**Goal:** implement a generic exercise for Chapter 22, Expected information gain. Estimated time: 60–90 minutes. Prerequisites: Python, NumPy and pytest. This toy uses synthetic data and is not a HALO implementation.

## What to create

Implement `finite_eig(prior: np.ndarray, outcomes: np.ndarray) -> float` in `lab_solution.py`. Follow the input and output contracts stated by the signature and docstring in `starter.py`.

## Steps

Use paired finite samples: rows are prior parameter draws and columns are simulated outcomes under one measurement. Estimate mutual information from the empirical joint and product of marginals with smoothed categorical counts; reject an empty or misaligned design.

## Graded hints

Hint 1: mutual information compares joint frequency to the product of marginals.
Hint 2: `sum(pxy * log(pxy/(px*py)))`.
Hint 3: count pairs; normalize; compute marginals; sum log ratio.


## Run on Windows PowerShell

From the project root: `python -m pytest -q docs/book/labs/lab22_1_nested_eig/test_lab.py`. To run the private three-way gate: `python tools/book_labs_check.py lab22_1_nested_eig`. Expected runtime is under two seconds on CPU.

## What the tests check

`test_lab.py` checks: A perfectly associated binary table has positive information; an independent table has value near zero under the stated add-one smoothing; invalid dimensions fail. The lab checker additionally confirms that the starter fails, the ignored reference passes, and a deliberate mutant fails.

## Common pitfalls

Do not use global random state, skip validation, or turn an unknown input into a plausible value. Keep a hash separate from the readable provenance. Tests here establish toy behavior only.

## Extensions

Add property-based cases and test how the contract behaves at its boundaries. Record the seed and verify behavior under a second seed. Preserve deterministic outputs for identical inputs.

## Link to HALO

Conceptual preparation for the Chapter 20 training and diagnostic contracts; these exercises do not import or implement any file under `farm_twin/halo/`.
