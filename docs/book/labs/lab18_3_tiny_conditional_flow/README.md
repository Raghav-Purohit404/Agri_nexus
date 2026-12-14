# Lab 18.3 — Tiny conditional affine-flow NPE

**Goal and section:** fit a small conditional density in §18 Amortized inference. Estimated time: 2 hours. Prerequisites: least squares and Gaussian sampling.

**Create:** `fit_conditional_flow(context:(n,c), theta:(n,d)) -> (coef:(c+1,d), scale:(d,))` fits a linear conditional mean and residual scale; `sample_conditional_flow(context:(c,), coef, scale, n_samples, rng) -> samples:(n_samples,d)` samples a diagonal Gaussian. This is a deliberately restricted conditional affine flow, not a neural spline estimator.

**Steps:** (1) validate aligned finite matrices; (2) add an intercept column; (3) solve least squares using a stable solver; (4) compute residual scale per parameter; (5) sample base standard normals from the explicit Generator; (6) transform them by conditional mean and scale; (7) inspect held-out conditional means.

**Run:** `python -m pytest -q docs/book/labs/lab18_3_tiny_conditional_flow/test_lab.py`; expected under 1 s. Tests check recovery of a known linear mean, seeded sampling, shape, and invalid count.

**Pitfalls:** fit and score on the same rows; omit intercept; use global random state; interpret the diagonal Gaussian as a multimodal posterior. **Extensions:** add nonlinear basis features; compare with a two-component mixture and held-out log score. **Link to HALO:** conceptual preparation for `farm_twin/halo/flows.py::SplineFlowHead.sample(self, e_z: Any, n_samples: int = 256) -> Any`; the toy uses a linear context and diagonal affine base.
