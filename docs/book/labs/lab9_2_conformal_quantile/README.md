# Lab 9.2 — Split-conformal residual quantile

Implement `conformal_quantile(residuals, alpha)`. Inputs are absolute prediction residuals from a calibration set whose seasons were excluded from model fitting. For N calibration residuals, use one-based rank `k = ceil((N + 1) * (1 - alpha))`; return infinity when `k > N`, otherwise return the k-th smallest residual. Require a non-empty finite one-dimensional vector and `0 < alpha < 1`.

The test arrays are synthetic. This helper's marginal coverage statement depends on exchangeability between calibration and future examples; farm seasons may be dependent, so the project's season-blocked design and deployment assumptions must be reviewed. This lab does not establish calibrated farm intervals.

Run `python -m pytest docs/book/labs/lab9_2_conformal_quantile/test_lab.py -q`, then `python tools/book_labs_check.py lab9_2_conformal_quantile`.

Expected properties: increasing residuals cannot lower the threshold; permuting calibration residuals leaves it unchanged; a rank above N returns infinity. Tests hand-check finite-sample ranks and invalid inputs. Common pitfall: using NumPy's interpolated percentile rather than the specified order statistic. Extension: compare the finite-sample helper against a season-block bootstrap under synthetic autocorrelation.
