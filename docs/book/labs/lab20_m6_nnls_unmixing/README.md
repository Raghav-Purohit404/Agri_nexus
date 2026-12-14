# Lab 20.M6 — Non-negative mixed-pixel unmixing

**Goal and learning:** build a generic, testable analogue of non-negative mixed-pixel unmixing. Estimated time: 1–2 hours. Prerequisites: NumPy arrays, probability, and pytest. Re-read §20.2 M6; Chapter 19, mixed-modality evidence. This exercise uses synthetic data only and does not implement or import HALO internals.

## What to create

Implement the following in `lab_solution.py`: `unmix_nonnegative(spectrum: np.ndarray, endmembers: np.ndarray) -> tuple[np.ndarray, float]`. Contract and shapes: spectrum `(bands,)`; endmembers `(bands, components)`; returns nonnegative abundances `(components,)` and residual L2 norm. Abundances are not constrained to sum to one by this NNLS exercise.

## Steps

1. Validate finite arrays with matching band dimension and at least one component. 2. Solve `min ||E a - x||₂` subject to `a >= 0` using SciPy's established NNLS routine. 3. Recompute residual from returned coefficients. 4. Check exact synthetic mixture and non-negativity. 5. State that this toy does not handle atmospheric correction, endmember uncertainty, or plot PSF geometry.

## Run on Windows PowerShell

From the repository root in the Python 3.11 environment, run `python -m pytest -q docs/book/labs/lab20_m6_nnls_unmixing/test_lab.py`. Expected runtime is under 2 seconds on CPU. The starter intentionally raises `NotImplementedError`; after implementing the contract, pytest should report all tests passing. The main project test suite excludes these exercise tests.

## What the tests check

`test_lab.py` includes deterministic contract and boundary tests. A synthetic mixture built as E@[0.25, 0.75] is recovered within numerical tolerance when endmembers are independent. Coefficients are nonnegative and reported residual equals direct reconstruction error. The checker also verifies that the starter fails, the ignored private reference passes, and the deliberately wrong mutant is caught; only the private local reference is used for that gate.

## Common pitfalls

Unconstrained least squares can create negative cover; forcing abundances to sum to one changes the NNLS contract; treating a mixed 10 m pixel as a pure plot measurement. A passing toy test establishes behavior only for this exercise's declared input contract. It does not establish field accuracy, a calibrated farm posterior, or operational readiness.

## Extensions

Try a vectorized or batched version, then add property-based tests for a wider range of shapes and valid parameter values. Compare results under at least two independent random seeds and report uncertainty rather than only the best run. Add a failure case for a realistic missing-data or support violation.

## Link to HALO

This toy prepares you conceptually for `farm_twin/halo/plotpure/unmixing.py::PlotPureUnmixingNetwork.forward` and `compute_unmixing_loss`. It deliberately has different signatures, simpler inputs, and no real farm measurements, model weights, or promotion authority.
