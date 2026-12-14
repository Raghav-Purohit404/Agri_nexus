# Lab 18.4 — Simulation-based calibration ranks

**Goal and section:** implement scalar component ranks from §18 Posterior diagnostics. Estimated time: 90 minutes. Prerequisites: order statistics and prior-predictive simulation.

**Create:** `sbc_ranks(truth: np.ndarray, draws: np.ndarray) -> np.ndarray`. Shapes: truth `(n,d)`, posterior draws `(n,m,d)`, output integer ranks `(n,d)` in `[0,m]`. The exercise uses mid-ranks for exact ties; production SBC may use randomized tie breaking.

**Steps:** (1) validate shapes/finiteness; (2) compare each draw with its matching truth component; (3) count strict less-than and equal values; (4) assign the documented tie convention; (5) histogram ranks across independent prior-predictive replicates; (6) compare deviations with sampling variability; (7) use a concentrated/overconfident fixture to show a nonuniform histogram.

**Run:** `python -m pytest -q docs/book/labs/lab18_4_sbc_ranks/test_lab.py`; expected under 2 s. Tests check approximate uniform ranks under an exchangeable Gaussian construction, tie policy, and shapes. Threshold is a deterministic smoke criterion, not a general calibration cutoff.

**Pitfalls:** include truth among draws inconsistently; rank across parameters; ignore ties; use posterior samples from a different model. **Extensions:** randomized ties; run separately by parameter and masking regime. **Link to HALO:** prepares for `farm_twin/halo/diagnostics.py::compute_sbc_ranks(posterior_draws: NDArray[Any], ground_truth: NDArray[Any]) -> NDArray[Any]`; toy inputs are scalar arrays.
