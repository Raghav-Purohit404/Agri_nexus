# Lab 7.1 — Shrink a synthetic yield multiplier toward a prior

Implement `update_multiplier` in `starter.py`. For each positive simulated and observed pair, form the ratio `observed/simulated`. Assume those synthetic ratios are independent Normal observations of a shared multiplier with known standard deviation `ratio_sd`, and a Normal prior with mean `prior_mean` and standard deviation `prior_sd`. Return the posterior mean and variance using precision weighting.

This is a toy conjugate calculation, not the project's full crop calibration model. Validate equal vector lengths, positive finite simulated/observed values and standard deviations. With no observations, return the prior unchanged. Do not use real farm data or modify the project parameter registry.

Run: `python -m pytest docs/book/labs/lab7_1_multiplier_shrinkage/test_lab.py -q`; then run `python tools/book_labs_check.py lab7_1_multiplier_shrinkage`.

Expected properties: posterior variance is positive and no larger than the prior variance; the posterior mean lies between prior mean and sample ratio mean; more observations at the same ratio reduce posterior variance. Tests use labeled synthetic values and check prior-only behavior and malformed input. Pitfall: weighting means by sample count rather than by precision. Extensions: allow known heteroscedastic ratio errors and compare with a season-blocked evaluation design.
