# Lab 19.6 — Hierarchical normal-normal shrinkage

**Goal and section:** implement partial pooling in §19 Hierarchical partial pooling. Estimated time: 60 minutes. Prerequisites: Gaussian precision and Bayes’ rule.

**Create:** `normal_normal_posterior(prior_mean: float, prior_var: float, observations: np.ndarray, obs_var: np.ndarray) -> (mean, variance)`. Observation vectors have shape `(n_plots,)`; returned vectors have the same shape. Each plot has one normal observation and shares a normal prior.

**Steps:** validate positive finite variances; convert prior and observation variances to precision; add precisions; compute posterior variance; form the precision-weighted mean; compare with the closed form and show a noisy plot shrinks more strongly.


**Run:** `python -m pytest -q docs/book/labs/lab19_6_partial_pooling/test_lab.py`; expected under 1 s. Tests check analytic mean/variance and stronger shrinkage for noisier observations.

**Pitfalls:** average by sample count rather than precision; confuse variance with standard deviation; share a prior without checking exchangeability; report posterior mean without uncertainty. **Extensions:** estimate hyperparameters; add correlated plot effects. **Link to HALO:** conceptual link to `farm_twin/halo/hierarchy.py` posterior hierarchy functions; Chapter 20 lists exact signatures.
