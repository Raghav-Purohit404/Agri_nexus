# Lab 25.1 — QCBM on a local statevector simulator

**Goal:** implement a generic exercise for Chapter 25, QCBM. Estimated time: 60–90 minutes. Prerequisites: Python, NumPy and pytest. This toy uses synthetic data and is not a HALO implementation.

## What to create

Implement `born_probabilities(state: np.ndarray) -> np.ndarray` in `lab_solution.py`. Follow the input and output contracts stated by the signature and docstring in `starter.py`.

## Steps

Validate a finite complex state vector; normalize only if the task explicitly requests it (here reject non-unit states); compute squared amplitudes; ensure probabilities sum to one.

## Graded hints

Hint 1: amplitudes are not probabilities.
Hint 2: Born probabilities are `abs(state)**2`.
Hint 3: check power-of-two length, norm, square magnitude and return.


## Run on Windows PowerShell

From the project root: `python -m pytest -q docs/book/labs/lab25_1_qcbm/test_lab.py`. To run the private three-way gate: `python tools/book_labs_check.py lab25_1_qcbm`. Expected runtime is under two seconds on CPU.

## What the tests check

`test_lab.py` checks: The equal superposition state produces [0.5,0.5]; basis state gives a one-hot distribution; non-normalized state is rejected. The lab checker additionally confirms that the starter fails, the ignored reference passes, and a deliberate mutant fails.

## Common pitfalls

Do not use global random state, skip validation, or turn an unknown input into a plausible value. Keep a hash separate from the readable provenance. Tests here establish toy behavior only.

## Extensions

Add property-based cases and test how the contract behaves at its boundaries. Record the seed and verify behavior under a second seed. Preserve deterministic outputs for identical inputs.

## Link to HALO

Conceptual preparation for the Chapter 20 training and diagnostic contracts; these exercises do not import or implement any file under `farm_twin/halo/`.
