# Lab 20.M7 — Integration harness and protocols

**Goal and learning:** build a generic, testable analogue of integration harness and protocols. Estimated time: 1–2 hours. Prerequisites: NumPy arrays, probability, and pytest. Re-read §20.2 M7; Chapter 16, reproducible verification. This exercise uses synthetic data only and does not implement or import HALO internals.

## What to create

Implement the following in `lab_solution.py`: `run_toy_protocols(prior_sampler: Callable, simulator: Callable, diagnostic: Callable, seed: int) -> dict[str, object]`. Contract and shapes: returns a JSON-serializable report containing seed, prior draw hash, simulation count, diagnostic value, and status `TESTED_SYNTHETIC_ONLY`; this lab cannot return a promotion decision.

## Steps

1. Create an explicit Generator from the supplied seed. 2. Call the prior sampler with that generator. 3. Pass its result to the simulator. 4. Pass truth and simulated evidence to the diagnostic. 5. Hash canonical serialized inputs and emit a structured report. 6. Propagate failures and never convert them into success status.

## Run on Windows PowerShell

From the repository root in the Python 3.11 environment, run `python -m pytest -q docs/book/labs/lab20_m7_integration_harness/test_lab.py`. Expected runtime is under 2 seconds on CPU. The starter intentionally raises `NotImplementedError`; after implementing the contract, pytest should report all tests passing. The main project test suite excludes these exercise tests.

## What the tests check

`test_lab.py` includes deterministic contract and boundary tests. Repeated seed and deterministic callbacks give identical hashes/reports; a different seed changes the draw hash. Exceptions propagate. Status remains synthetic-only and contains no promotion field. The checker also verifies that the starter fails, the ignored private reference passes, and the deliberately wrong mutant is caught; only the private local reference is used for that gate.

## Common pitfalls

Hashing repr strings with unstable addresses; swallowing callback errors; writing status `PROMOTED` from a test harness; confusing reproducibility with validity. A passing toy test establishes behavior only for this exercise's declared input contract. It does not establish field accuracy, a calibrated farm posterior, or operational readiness.

## Extensions

Try a vectorized or batched version, then add property-based tests for a wider range of shapes and valid parameter values. Compare results under at least two independent random seeds and report uncertainty rather than only the best run. Add a failure case for a realistic missing-data or support violation.

## Link to HALO

This toy prepares you conceptually for `farm_twin/halo/infer.py::run_inference`, `registry.py::package_halo_artifact`, and `handoff_to_promotion_gate`. It deliberately has different signatures, simpler inputs, and no real farm measurements, model weights, or promotion authority.
