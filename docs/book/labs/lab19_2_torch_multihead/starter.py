import torch
def multihead_self_attention(x: torch.Tensor, wq: torch.Tensor, wk: torch.Tensor, wv: torch.Tensor, wo: torch.Tensor, n_heads: int) -> torch.Tensor:
    """x:(B,N,D), projections:(D,D), return:(B,N,D)."""
    raise NotImplementedError
def masked_mean_pool(x: torch.Tensor, mask: torch.Tensor) -> torch.Tensor:
    """x:(B,N,D), boolean mask:(B,N), return:(B,D)."""
    raise NotImplementedError
