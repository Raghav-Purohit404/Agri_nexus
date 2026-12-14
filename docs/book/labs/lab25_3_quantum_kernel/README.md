# Lab 25.3 — Quantum-kernel Gram matrix versus RBF

**Goal:** implement a generic exercise for Chapter 25, Quantum kernels. Estimated time: 60–90 minutes. Prerequisites: Python, NumPy and pytest. This toy uses synthetic data and is not a HALO implementation.

## What to create

Implement `rbf_gram(x: np.ndarray, gamma: float) -> np.ndarray` in `lab_solution.py`. Follow the input and output contracts stated by the signature and docstring in `starter.py`.

## Steps

Validate a finite matrix and positive gamma; compute squared pairwise Euclidean distances; apply the RBF kernel; return a symmetric Gram matrix with unit diagonal.

## Graded hints

Hint 1: begin with a strong classical baseline.
Hint 2: `Kij = exp(-gamma * ||xi-xj||^2)`.
Hint 3: pairwise differences; squared norm; exponential; test PSD.


## Run on Windows PowerShell

From the project root: `python -m pytest -q docs/book/labs/lab25_3_quantum_kernel/test_lab.py`. To run the private three-way gate: `python tools/book_labs_check.py lab25_3_quantum_kernel`. Expected runtime is under two seconds on CPU.

## What the tests check

`test_lab.py` checks: Symmetry, unit diagonal, and positive-semidefinite eigenvalues within floating-point tolerance; invalid gamma fails. The lab checker additionally confirms that the starter fails, the ignored reference passes, and a deliberate mutant fails.

## Common pitfalls

Do not use global random state, skip validation, or turn an unknown input into a plausible value. Keep a hash separate from the readable provenance. Tests here establish toy behavior only.

## Extensions

Add property-based cases and test how the contract behaves at its boundaries. Record the seed and verify behavior under a second seed. Preserve deterministic outputs for identical inputs.

## Link to HALO

Conceptual preparation for the Chapter 20 training and diagnostic contracts; these exercises do not import or implement any file under `farm_twin/halo/`.
