# Lab 20.M4 — Discrepancy injection and typicality

**Goal and learning:** build a generic, testable analogue of discrepancy injection and typicality. Estimated time: 2 hours. Prerequisites: NumPy arrays, probability, and pytest. Re-read §20.2 M4; Chapter 18, model misspecification. This exercise uses synthetic data only and does not implement or import HALO internals.

## What to create

Implement the following in `lab_solution.py`: `inject_discrepancy(time: np.ndarray, signal: np.ndarray, bias: float = 0.0, timing_shift: float = 0.0, multiplier: float = 1.0) -> np.ndarray; typicality_score(observation: np.ndarray, center: np.ndarray, covariance: np.ndarray) -> float`. Contract and shapes: time and signal `(n,)`, output `(n,)`; typicality inputs vector `(d,)`, center `(d,)`, covariance `(d,d)`, output nonnegative Mahalanobis distance.

## Steps

1. Validate strictly increasing time, aligned finite signals, and a finite multiplier. 2. Apply the shift by interpolation at `time - timing_shift`, with documented endpoint behavior. 3. Apply multiplier and additive bias. 4. For typicality, solve the covariance system rather than explicitly inverting covariance. 5. Compare injected cases and distinguish score magnitude from a calibrated rejection threshold.

## Run on Windows PowerShell

From the repository root in the Python 3.11 environment, run `python -m pytest -q docs/book/labs/lab20_m4_discrepancy/test_lab.py`. Expected runtime is under 2 seconds on CPU. The starter intentionally raises `NotImplementedError`; after implementing the contract, pytest should report all tests passing. The main project test suite excludes these exercise tests.

## What the tests check

`test_lab.py` includes deterministic contract and boundary tests. With zero shift, signal `[1,2]`, bias 1, multiplier 2 returns `[3,5]`. A unit covariance gives squared Mahalanobis distance equal to the sum of squared residuals. Singular covariance is rejected. The checker also verifies that the starter fails, the ignored private reference passes, and the deliberately wrong mutant is caught; only the private local reference is used for that gate.

## Common pitfalls

Circularly rolling a signal to represent time shift; using Euclidean distance when covariance is not identity; calling raw distance a p-value or a validated typicality gate. A passing toy test establishes behavior only for this exercise's declared input contract. It does not establish field accuracy, a calibrated farm posterior, or operational readiness.

## Extensions

Try a vectorized or batched version, then add property-based tests for a wider range of shapes and valid parameter values. Compare results under at least two independent random seeds and report uncertainty rather than only the best run. Add a failure case for a realistic missing-data or support violation.

## Link to HALO

This toy prepares you conceptually for `farm_twin/halo/discrepancy.py::sample_discrepancy`, `apply_discrepancy`, and `TypicalityGate.evaluate`. It deliberately has different signatures, simpler inputs, and no real farm measurements, model weights, or promotion authority.
