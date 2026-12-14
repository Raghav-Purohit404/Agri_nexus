# Lab 19.4 — Pooling by multi-head attention (PMA core)

**Goal and section:** map a variable-sized set to fixed-size summaries in §19 ISAB and PMA. Estimated time: 60 minutes. Prerequisites: scaled attention.

**Create:** `pma(x: np.ndarray, seeds: np.ndarray, mask: np.ndarray | None=None) -> np.ndarray`; `x:(B,N,D)`, seeds `(S,D)`, optional valid mask `(B,N)`, output `(B,S,D)`. This NumPy exercise implements the single-head pooling core; the repository stub exposes a multi-head PyTorch module.

**Steps:** validate; compute seed-to-token dot products; scale by `sqrt(D)`; apply a stable softmax over tokens, after masking invalid positions; weight the values; verify output shape does not depend on N and token permutation does not change pooled output.


**Run:** `python -m pytest -q docs/book/labs/lab19_4_pma_pooling/test_lab.py`; expected under 1 s. Tests check fixed output shape, invariance, and mask exclusion.

**Pitfalls:** softmax over D rather than N; allow all-masked rows; accidentally return one value per input token; omit the fixed seed dimension. **Extensions:** multiple heads; learned seed initialization and permutation tests. **Link to HALO:** prepares for `farm_twin/halo/encoder.py::PoolingByMultiheadAttention.forward(self: None, x: Any, pad_mask: Any = None) -> Any`.
