# Lab 18.1 — Change of variables

**Goal and section:** verify the one-dimensional density change in §18 Normalizing flows. Estimated time: 45 minutes. Prerequisites: Gaussian log density and logarithms.

**Create:** implement `affine_log_prob(x: np.ndarray, loc: float, scale: float) -> np.ndarray`. Input `x` has shape `(n,)`; output has shape `(n,)`. It evaluates the density of `X=loc+scale*Z`, with `Z~N(0,1)` and `scale>0`.

**Steps:** (1) validate a finite vector and positive finite scale; (2) compute `z=(x-loc)/scale`; (3) evaluate standard-normal log density; (4) subtract `log(scale)`; (5) compare to the analytic transformed normal at two points.

**Run (PowerShell):** `python -m pytest -q docs/book/labs/lab18_1_change_of_variables/test_lab.py`; expected under 1 s on CPU. Test 1 checks analytic values; test 2 checks invalid shape and zero scale.

**Pitfalls:** omit Jacobian; use `log(abs(scale))` without defining negative orientation; broadcast a column vector; compare densities rather than log densities. **Extensions:** derive the 2D diagonal-scale formula; numerically integrate the density. **Link to HALO:** conceptual preparation for `farm_twin/halo/flows.py::SplineFlowHead.log_prob(self, theta: Any, e_z: Any) -> Any`; the toy is 1D affine and the stub describes a higher-dimensional conditional spline flow.
