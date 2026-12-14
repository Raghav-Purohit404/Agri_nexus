import numpy as np
import torch

class ConditionalGaussian(torch.nn.Module):
    """Linear neural posterior q(theta|x); input and output batches have shape (n,1)."""
    def __init__(self) -> None:
        super().__init__()
        raise NotImplementedError

    def forward(self, observation: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        """Return conditional mean and positive variance, each shape (n,1)."""
        raise NotImplementedError

def fit_npe(theta: np.ndarray, observation: np.ndarray, steps: int = 300, seed: int = 7) -> ConditionalGaussian:
    """Fit the conditional Gaussian log score using fixed scalar summary x."""
    raise NotImplementedError

def sbc_ranks(truth: np.ndarray, draws: np.ndarray) -> np.ndarray:
    """Return tie-free ranks for truth (n,) against draws (n,m)."""
    raise NotImplementedError
