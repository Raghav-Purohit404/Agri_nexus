# Lab 22.2 — Unmixing coefficient uncertainty by bootstrap

**Goal:** implement a generic exercise for Chapter 22, Uncertainty propagation. Estimated time: 60–90 minutes. Prerequisites: Python, NumPy and pytest. This toy uses synthetic data and is not a HALO implementation.

## What to create

Implement `bootstrap_abundance(spectrum: np.ndarray, endmembers: np.ndarray, sigma: float, n_boot: int, seed: int) -> np.ndarray` in `lab_solution.py`. Follow the input and output contracts stated by the signature and docstring in `starter.py`.

## Steps

Validate spectrum/endmember shapes and positive measurement sigma; use an explicit Generator; add Gaussian observation perturbations; solve nonnegative least squares for each replicate; return the abundance matrix without labelling it field uncertainty.

## Graded hints

Hint 1: uncertainty here is conditional on fixed endmembers.
Hint 2: perturb observations using the caller's seeded Generator.
Hint 3: repeat noise draw; solve NNLS; stack coefficient vectors.


## Run on Windows PowerShell

From the project root: `python -m pytest -q docs/book/labs/lab22_2_unmix_uncertainty/test_lab.py`. To run the private three-way gate: `python tools/book_labs_check.py lab22_2_unmix_uncertainty`. Expected runtime is under two seconds on CPU.

## What the tests check

`test_lab.py` checks: Seeded call is repeatable; returned values are nonnegative with expected dimensions; positive perturbation yields replicate variation for a nondegenerate fixture. The lab checker additionally confirms that the starter fails, the ignored reference passes, and a deliberate mutant fails.

## Common pitfalls

Do not use global random state, skip validation, or turn an unknown input into a plausible value. Keep a hash separate from the readable provenance. Tests here establish toy behavior only.

## Extensions

Add property-based cases and test how the contract behaves at its boundaries. Record the seed and verify behavior under a second seed. Preserve deterministic outputs for identical inputs.

## Link to HALO

Conceptual preparation for the Chapter 20 training and diagnostic contracts; these exercises do not import or implement any file under `farm_twin/halo/`.
