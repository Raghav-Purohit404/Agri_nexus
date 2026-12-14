# Lab 18.2 — Affine coupling layer

**Goal and section:** implement an invertible masked transform from §18 Normalizing flows. Estimated time: 90 minutes. Prerequisites: broadcasting, exponential/logarithm, Jacobian determinant.

**Create:** implement `coupling_forward(x, mask, shift, log_scale) -> (y, logdet)` and `coupling_inverse(y, mask, shift, log_scale) -> x`. `x`, `shift`, and `log_scale` are `(batch,d)` float arrays; `mask` is `(d,)` boolean. Masked coordinates pass unchanged; other coordinates transform elementwise. Conditioner outputs are supplied to isolate the coupling math.

**Steps:** (1) validate shapes/finiteness; (2) broadcast the active mask; (3) transform active coordinates; (4) sum active log scales across features; (5) invert with subtraction and negative exponent; (6) verify round-trip and determinant cancellation.

**Run:** `python -m pytest -q docs/book/labs/lab18_2_affine_coupling/test_lab.py`; expected under 1 s. Test 1 checks exact inverse and opposite Jacobian; test 2 checks fixed coordinates.

**Pitfalls:** sum over batch instead of features; apply shift to fixed coordinates; use `scale` where `log_scale` is expected; allow overflow from extreme logs. **Extensions:** compose alternating masks; add scale clipping with an explicit bound. **Link to HALO:** prepares for `farm_twin/halo/flows.py::SplineFlowHead` conditioning and log-probability contract; no HALO code is imported or reproduced.
