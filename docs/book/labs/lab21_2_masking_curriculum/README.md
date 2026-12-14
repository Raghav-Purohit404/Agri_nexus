# Lab 21.2 — Masking curriculum schedule

**Goal:** implement a generic exercise for Chapter 21, Masking curriculum. Estimated time: 60–90 minutes. Prerequisites: Python, NumPy and pytest. This toy uses synthetic data and is not a HALO implementation.

## What to create

Implement `keep_probability(epoch: int, total_epochs: int, dense_start: float = 0.95, sparse_end: float = 0.4) -> float` in `lab_solution.py`. Follow the input and output contracts stated by the signature and docstring in `starter.py`.

## Steps

Validate the epoch range and probabilities; map the epoch linearly from dense_start to sparse_end; clamp the last epoch exactly; keep the schedule deterministic and monotone.

## Graded hints

Hint 1: endpoints should be exact.
Hint 2: linear interpolation uses `epoch/(total_epochs-1)`.
Hint 3: validate; compute fraction; interpolate; return float.


## Run on Windows PowerShell

From the project root: `python -m pytest -q docs/book/labs/lab21_2_masking_curriculum/test_lab.py`. To run the private three-way gate: `python tools/book_labs_check.py lab21_2_masking_curriculum`. Expected runtime is under two seconds on CPU.

## What the tests check

`test_lab.py` checks: Start and end equal configured bounds; probabilities stay within [0,1]; schedule never increases; invalid bounds fail. The lab checker additionally confirms that the starter fails, the ignored reference passes, and a deliberate mutant fails.

## Common pitfalls

Do not use global random state, skip validation, or turn an unknown input into a plausible value. Keep a hash separate from the readable provenance. Tests here establish toy behavior only.

## Extensions

Add property-based cases and test how the contract behaves at its boundaries. Record the seed and verify behavior under a second seed. Preserve deterministic outputs for identical inputs.

## Link to HALO

Conceptual preparation for the Chapter 20 training and diagnostic contracts; these exercises do not import or implement any file under `farm_twin/halo/`.
