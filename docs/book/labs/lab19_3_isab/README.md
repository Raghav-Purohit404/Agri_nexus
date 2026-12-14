# Lab 19.3 — Induced set attention

**Goal and section:** implement the two attention steps in §19 ISAB and PMA. Estimated time: 90 minutes. Prerequisites: scaled attention and NumPy einsum.

**Create:** `isab(x: np.ndarray, inducing: np.ndarray) -> np.ndarray`; `x:(B,N,D)`, inducing vectors `(M,D)`, output `(B,N,D)`. The toy uses raw dot products and values to isolate the inducing-point structure; it is not a full trained Set Transformer block.

**Steps:** validate dimensions; let inducing vectors query the input set; stably softmax over N and aggregate X into H `(B,M,D)`; let each input query H; softmax over M and aggregate H; test output under input permutation and varying N.


**Run:** `python -m pytest -q docs/book/labs/lab19_3_isab/test_lab.py`; expected under 1 s. Tests check shape, permutation equivariance, and feature mismatch.

**Pitfalls:** normalize along inducing dimension in pass one; transpose batch axes incorrectly; use an empty inducing set; assume inducing vectors are physical plot zones. **Extensions:** add learned projections; compare pairwise operation counts for N and M. **Link to HALO:** prepares for `farm_twin/halo/encoder.py::InducedSetAttentionBlock.forward(self: None, x: Any, pad_mask: Any = None) -> Any`.
