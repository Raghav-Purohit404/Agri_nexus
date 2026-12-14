from __future__ import annotations
import numpy as np

def analysis_step(ensemble: np.ndarray, observation: np.ndarray, H: np.ndarray, R: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """Return a stochastic EnKF analysis ensemble using an explicit Generator."""
    raise NotImplementedError("implement the EnKF analysis step")
