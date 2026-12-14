# Lab 20.M1 — Fixed-summary neural posterior estimator and SBC

**Goal and learning:** train the smallest conditional neural density estimator that can be checked against a known posterior, then compute simulation-based calibration ranks. Estimated time: 2–3 hours. Prerequisites: Gaussian log density, PyTorch tensors, and conditional probability. Re-read Chapter 20, M1 and Chapter 18, posterior diagnostics. This is a one-dimensional synthetic case; it is not a farm posterior or a HALO implementation.

## What to create

In `lab_solution.py`, implement `ConditionalGaussian(torch.nn.Module)`, `fit_npe(theta: np.ndarray, observation: np.ndarray, steps: int = 300, seed: int = 7) -> ConditionalGaussian`, and `sbc_ranks(truth: np.ndarray, draws: np.ndarray) -> np.ndarray`. Training inputs are aligned float vectors `(n,)`, with the observation serving as a fixed-size scalar summary. The module accepts tensors `(batch,1)` and returns mean and variance `(batch,1)`. SBC accepts truth `(n,)` and posterior draws `(n,m)` and returns ranks in `[0,m]`.

## Steps

1. Define a linear mean layer and a learned scalar log variance; exponentiate the latter to keep variance positive.
2. Validate finite aligned arrays and a positive training-step count.
3. Create the network under an isolated Torch RNG context with the supplied seed.
4. Optimize the conditional Gaussian negative log score `0.5 * (log(var) + (theta - mean)^2 / var)` on synthetic prior-predictive pairs.
5. Return the fitted model in evaluation mode.
6. Compute ranks by counting posterior draws strictly below each truth; reject shape mismatches and non-finite values.
7. Compare predictions at observation 1 against the exact conjugate posterior for prior variance 1 and noise variance 0.25: mean 0.8, variance 0.2.

## Run on Windows PowerShell

Use the isolated CPU Torch lab environment from Appendix H: `.book-labs/torch311/Scripts/python.exe -m pytest -q docs/book/labs/lab20_m1_summary_npe_sbc/test_lab.py`. The private checker command is `python tools/book_labs_check.py --python .book-labs/torch311/Scripts/python.exe lab20_m1_summary_npe_sbc`. Expected runtime is under 20 seconds on CPU. The project core does not depend on Torch for this lab.

## What the tests check

The fitted conditional mean and variance at `x=1` are within 0.06 of analytic values 0.8 and 0.2; this tolerance accounts for finite training steps and float32 optimization. A held-out prior-predictive SBC run uses seed 808, 300 independent cases, 100 posterior draws, and five rank bins; each bin must contain 25–95 cases. This broad range catches severe miscalibration without claiming a general calibration guarantee. A hand-computed rank test and shape rejection protect the rank helper.

## Common pitfalls

Using the global Torch seed outside an isolated RNG context; predicting variance instead of log variance; omitting the variance term in the log score; training on generated pairs that do not follow the stated simulator; confusing tie handling with random jitter; interpreting the one-dimensional conjugate case as a field result.

## Extensions and Link to HALO

Add a nonlinear simulator and compare a small hidden layer with the linear model using held-out simulations. Plot SBC rank counts over many independent prior-predictive cases and add replicate uncertainty. The related HALO contracts are `farm_twin/halo/poc_baseline.py::run_poc_baseline` and `farm_twin/halo/diagnostics.py::compute_sbc_ranks`; this exercise uses a simple conditional Gaussian, not HALO's proposed inference architecture.
