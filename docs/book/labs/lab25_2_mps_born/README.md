# Lab 25.2 — NumPy MPS Born sampling

**Goal:** implement a generic exercise for Chapter 25, MPS Born machines. Estimated time: 60–90 minutes. Prerequisites: Python, NumPy and pytest. This toy uses synthetic data and is not a HALO implementation.

## What to create

Implement `sample_product_mps(probabilities: np.ndarray, n_samples: int, rng: np.random.Generator) -> np.ndarray` in `lab_solution.py`. Follow the input and output contracts stated by the signature and docstring in `starter.py`.

## Steps

Validate independent per-site Bernoulli probabilities; draw an `(n_samples,n_sites)` binary array from the explicit Generator. This is a bond-dimension-one product MPS baseline, not an entangled model.

## Graded hints

Hint 1: this starter is the simplest MPS: independent sites.
Hint 2: draw a uniform array and compare each column with its probability.
Hint 3: validate; use `rng.random((n_samples,n_sites)) < probabilities`.


## Run on Windows PowerShell

From the project root: `python -m pytest -q docs/book/labs/lab25_2_mps_born/test_lab.py`. To run the private three-way gate: `python tools/book_labs_check.py lab25_2_mps_born`. Expected runtime is under two seconds on CPU.

## What the tests check

`test_lab.py` checks: Shape, binary support and seeded repeatability; empirical site frequencies approach configured probabilities within a Monte Carlo tolerance. The lab checker additionally confirms that the starter fails, the ignored reference passes, and a deliberate mutant fails.

## Common pitfalls

Do not use global random state, skip validation, or turn an unknown input into a plausible value. Keep a hash separate from the readable provenance. Tests here establish toy behavior only.

## Extensions

Add property-based cases and test how the contract behaves at its boundaries. Record the seed and verify behavior under a second seed. Preserve deterministic outputs for identical inputs.

## Link to HALO

Conceptual preparation for the Chapter 20 training and diagnostic contracts; these exercises do not import or implement any file under `farm_twin/halo/`.
