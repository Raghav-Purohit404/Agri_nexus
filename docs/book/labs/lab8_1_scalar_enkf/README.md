# Lab 8.1 — Stochastic EnKF analysis step

Implement the scalar observation case of a stochastic Ensemble Kalman Filter in `starter.py`. Use the explicit NumPy `Generator`; do not seed global state. Compute ensemble mean and anomalies, mapped-observation anomalies `H @ X`, sample cross covariance and observation covariance, Kalman gain, perturbed observations sampled from covariance `R`, and analysis ensemble. Validate compatible shapes and finite arrays. This toy linear case is synthetic and is not farm observation assimilation.

Run `python -m pytest docs/book/labs/lab8_1_scalar_enkf/test_lab.py -q`, then `python tools/book_labs_check.py lab8_1_scalar_enkf`.

Expected properties: same seed and inputs produce identical ensemble; state shape is preserved; the posterior mean moves toward an informative observation; malformed matrix dimensions fail. Tests explain deterministic replay and shape validation. Pitfall: perturbing observations with the wrong covariance scale or using population covariance instead of sample covariance. Extension: compare stochastic EnKF with the analytic scalar Kalman posterior as ensemble size increases.
