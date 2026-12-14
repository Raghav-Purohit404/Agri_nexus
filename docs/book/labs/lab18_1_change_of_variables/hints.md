Hint 1: density mass must be conserved under stretching. Hint 2: `log q(x)=log phi((x-loc)/scale)-log(scale)`. Hint 3 (outline): `z=(x-loc)/scale; base=normal_logpdf(z); return base-log(scale)` (illustrative only; not a complete function).

**Run (PowerShell):** `python -m pytest -q docs/book/labs/lab18_1_change_of_variables/test_lab.py`; expected under 1 s on CPU. Test 1 checks analytic values; test 2 checks invalid shape and zero scale.

**Pitfalls:** omit Jacobian; use `log(abs(scale))` without defining negative orientation; broadcast a column vector; compare densities rather than log densities. **Extensions:** derive the 2D diagonal-scale formula; numerically integrate the density. **Link to HALO:** conceptual preparation for `farm_twin/halo/flows.py::SplineFlowHead.log_prob(self, theta: Any, e_z: Any) -> Any`; the toy is 1D affine and the stub describes a higher-dimensional conditional spline flow.
