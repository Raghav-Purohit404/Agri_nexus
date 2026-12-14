# Lab 18.6 — Fair CRPS from samples

**Goal and section:** score posterior predictive samples in §18 Posterior diagnostics. Estimated time: 45 minutes. Prerequisites: absolute error and pairwise sums.

**Create:** `fair_crps(observation: float, samples: np.ndarray) -> float`. `samples` has shape `(m,)`, `m>=2`; all values must be finite. Return the fair sample estimator `mean(|X-y|) - sum_{i != j}|Xi-Xj|/[2m(m-1)]`.

**Steps:** (1) validate observation and sample vector; (2) average absolute sample-to-observation distance; (3) compute the pairwise absolute-distance sum; (4) exclude diagonal and normalize by ordered pair count; (5) subtract half the pair term; (6) verify zero score for a degenerate sample at the observation.

**Run:** `python -m pytest -q docs/book/labs/lab18_6_fair_crps/test_lab.py`; expected under 1 s. Tests check a hand-computed two-member score, zero case, and invalid input.

**Pitfalls:** include the diagonal denominator incorrectly; halve the pair sum twice; report negative scores from a coding bug; compare differently scaled targets. **Extensions:** weighted ensembles; CRPS for an empirical mixture and bootstrap uncertainty. **Link to HALO:** relates to `farm_twin/halo/diagnostics.py` predictive-score methods; confirm exact stub signature in Chapter 20 before implementation.
