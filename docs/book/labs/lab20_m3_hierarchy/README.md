# Lab 20.M3 — Two-level hierarchical pooling

**Goal and learning:** build a generic, testable analogue of two-level hierarchical pooling. Estimated time: 2 hours. Prerequisites: NumPy arrays, probability, and pytest. Re-read §20.2 M3; Chapter 19, hierarchical partial pooling. This exercise uses synthetic data only and does not implement or import HALO internals.

## What to create

Implement the following in `lab_solution.py`: `pool_group_means(values: np.ndarray, variances: np.ndarray, group_ids: np.ndarray, global_mean: float, global_variance: float) -> tuple[np.ndarray, np.ndarray]`. Contract and shapes: values and variances `(n,)`, group IDs `(n,)`; returns sorted unique group labels, posterior means, and posterior variances per group.

## Steps

1. Validate aligned finite one-dimensional arrays and positive variances. 2. For each group, compute the precision of the global normal prior. 3. Add observation precisions and precision-weighted values. 4. Return posterior mean and reciprocal total precision. 5. Compare each result to a hand calculation and verify that noisier evidence shrinks more strongly.

## Run on Windows PowerShell

From the repository root in the Python 3.11 environment, run `python -m pytest -q docs/book/labs/lab20_m3_hierarchy/test_lab.py`. Expected runtime is under 2 seconds on CPU. The starter intentionally raises `NotImplementedError`; after implementing the contract, pytest should report all tests passing. The main project test suite excludes these exercise tests.

## What the tests check

`test_lab.py` includes deterministic contract and boundary tests. For prior mean 0 and variance 4, one observation 10 with variance 1 yields posterior mean 8 and variance 0.8; variance 100 yields mean 10/26 and variance 100/26. Group ordering is deterministic and groups remain separate. The checker also verifies that the starter fails, the ignored private reference passes, and the deliberately wrong mutant is caught; only the private local reference is used for that gate.

## Common pitfalls

Pooling all groups together; using variance where precision is needed; treating equal group IDs as evidence of actual plot exchangeability. A passing toy test establishes behavior only for this exercise's declared input contract. It does not establish field accuracy, a calibrated farm posterior, or operational readiness.

## Extensions

Try a vectorized or batched version, then add property-based tests for a wider range of shapes and valid parameter values. Compare results under at least two independent random seeds and report uncertainty rather than only the best run. Add a failure case for a realistic missing-data or support violation.

## Link to HALO

This toy prepares you conceptually for `farm_twin/halo/hierarchy.py::hierarchical_pooling` and `compute_partial_pooling_shrinkage`. It deliberately has different signatures, simpler inputs, and no real farm measurements, model weights, or promotion authority.
