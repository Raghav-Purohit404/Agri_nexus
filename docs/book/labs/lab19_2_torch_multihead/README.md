# Lab 19.2 — Multi-head self-attention in PyTorch

**Goal and section:** build the attention layer in §19 Attention mathematics. Estimated time: 2 hours. Re-read Chapter 19. Prerequisites: tensor reshape, matrix multiplication, softmax, and PyTorch CPU.

**Create:** `multihead_self_attention(x: torch.Tensor, wq: torch.Tensor, wk: torch.Tensor, wv: torch.Tensor, wo: torch.Tensor, n_heads: int) -> torch.Tensor`; `x:(B,N,D)`, weights `(D,D)`, result `(B,N,D)`. Also `masked_mean_pool(x, mask)->(B,D)` with boolean `mask:(B,N)`. The self-attention output is permutation equivariant; the pooled set vector is invariant.

**Steps:** validate shape and divisibility; project Q/K/V; reshape to `(B,H,N,D/H)`; compute scaled scores and softmax over keys; mix values; merge heads and apply output projection; compare outputs under a shared observation permutation; pool with the correspondingly permuted mask.


**Run:** activate the Appendix H Torch CPU lab environment, then `python -m pytest -q docs/book/labs/lab19_2_torch_multihead/test_lab.py`; expected under 3 s on CPU. Test 1 checks equivariance and invariant masked pooling; test 2 rejects non-divisible heads and empty masks.

**Pitfalls:** softmax over query axis; forget to transpose back; split feature width incorrectly; call equivariance “invariance”; let masked padding enter the pool. **Extensions:** add key-padding masks inside attention; compare head count and CPU timing. **Link to HALO:** prepares for `farm_twin/halo/encoder.py::MultiheadAttentionBlock.forward(self: None, x: Any, y: Any, mask: Any = None) -> Any`; the toy uses explicit matrices and no learned module parameters.
