# Lab 20.M5 — Greedy expected information gain

**Goal and learning:** build a generic, testable analogue of greedy expected information gain. Estimated time: 1–2 hours. Prerequisites: NumPy arrays, probability, and pytest. Re-read §20.2 M5; Chapter 11, value of information. This exercise uses synthetic data only and does not implement or import HALO internals.

## What to create

Implement the following in `lab_solution.py`: `rank_linear_measurements(candidates: np.ndarray, parameter_covariance: np.ndarray, noise_variances: np.ndarray) -> np.ndarray`. Contract and shapes: candidate rows `(K,D)` represent linear measurement vectors; covariance `(D,D)`; noise variances `(K,)`; returns candidate indices in descending Gaussian EIG.

## Steps

1. Validate covariance symmetry/positive definiteness and positive observation noise. 2. For each candidate vector a, calculate projected parameter variance `a.T @ Cov @ a`. 3. Calculate scalar Gaussian mutual information `0.5*log(1 + projected_variance/noise_variance)`. 4. Sort descending with stable index tie breaking. 5. Test against hand-computed scalar candidates.

## Run on Windows PowerShell

From the repository root in the Python 3.11 environment, run `python -m pytest -q docs/book/labs/lab20_m5_greedy_eig/test_lab.py`. Expected runtime is under 2 seconds on CPU. The starter intentionally raises `NotImplementedError`; after implementing the contract, pytest should report all tests passing. The main project test suite excludes these exercise tests.

## What the tests check

`test_lab.py` includes deterministic contract and boundary tests. For unit parameter variance, candidate coefficient 1 and noise variance 1, EIG equals `0.5*log(2)`. Lower observation noise must not decrease EIG for the same candidate. The checker also verifies that the starter fails, the ignored private reference passes, and the deliberately wrong mutant is caught; only the private local reference is used for that gate.

## Common pitfalls

Comparing information gain with expected utility; omitting measurement noise; ranking by variance alone when candidates have different costs (costs are intentionally outside this exercise). A passing toy test establishes behavior only for this exercise's declared input contract. It does not establish field accuracy, a calibrated farm posterior, or operational readiness.

## Extensions

Try a vectorized or batched version, then add property-based tests for a wider range of shapes and valid parameter values. Compare results under at least two independent random seeds and report uncertainty rather than only the best run. Add a failure case for a realistic missing-data or support violation.

## Link to HALO

This toy prepares you conceptually for `farm_twin/halo/design.py::compute_eig_bound` and `rank_measurements_greedy`. It deliberately has different signatures, simpler inputs, and no real farm measurements, model weights, or promotion authority.
