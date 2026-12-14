# Lab 20.M0 — Prior sampler and noisy observation process

**Goal and learning:** build a generic, testable analogue of prior sampler and noisy observation process. Estimated time: 1–2 hours. Prerequisites: NumPy arrays, probability, and pytest. Re-read §20.2 M0; Chapter 18, forward simulation. This exercise uses synthetic data only and does not implement or import HALO internals.

## What to create

Implement the following in `lab_solution.py`: `sample_prior_observations(n: int, rng: np.random.Generator, prior_sd: float = 1.0, noise_sd: float = 0.5) -> tuple[np.ndarray, np.ndarray]`. Contract and shapes: returns theta and y arrays, each `(n,)`; theta ~ Normal(0, prior_sd²), y = theta + epsilon, epsilon ~ Normal(0, noise_sd²).

## Steps

1. Validate n and positive finite scales. 2. Draw latent theta from the prior. 3. Draw independent measurement noise from the same explicit Generator. 4. Form y without changing the latent theta array. 5. Check seeded repeatability and empirical moments over a large fixed-seed sample.

## Run on Windows PowerShell

From the repository root in the Python 3.11 environment, run `python -m pytest -q docs/book/labs/lab20_m0_prior_observation/test_lab.py`. Expected runtime is under 2 seconds on CPU. The starter intentionally raises `NotImplementedError`; after implementing the contract, pytest should report all tests passing. The main project test suite excludes these exercise tests.

## What the tests check

`test_lab.py` includes deterministic contract and boundary tests. Shape and reproducibility; invalid sizes/scales raise ValueError; with seed 410 and n=20,000, sample means are within 0.03 of zero and empirical variances are within 0.06 of 1.0 and 1.25 respectively. These are broad Monte Carlo checks, not scientific parameter estimates. The checker also verifies that the starter fails, the ignored private reference passes, and the deliberately wrong mutant is caught; only the private local reference is used for that gate.

## Common pitfalls

Using global `np.random`; using one noise value for every theta; returning y in place of theta; confusing standard deviation with variance. A passing toy test establishes behavior only for this exercise's declared input contract. It does not establish field accuracy, a calibrated farm posterior, or operational readiness.

## Extensions

Try a vectorized or batched version, then add property-based tests for a wider range of shapes and valid parameter values. Compare results under at least two independent random seeds and report uncertainty rather than only the best run. Add a failure case for a realistic missing-data or support violation.

## Link to HALO

This toy prepares you conceptually for `farm_twin/halo/prior.py::sample_hyperprior` and `farm_twin/halo/obs_process.py::simulate_observation_noise` (the toy API is not the HALO API). It deliberately has different signatures, simpler inputs, and no real farm measurements, model weights, or promotion authority.
