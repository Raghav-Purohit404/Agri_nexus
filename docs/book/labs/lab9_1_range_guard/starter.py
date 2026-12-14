from __future__ import annotations
import numpy as np

def in_range(x: np.ndarray, lower: np.ndarray, upper: np.ndarray) -> bool:
    """Return True only for a finite vector inside inclusive training bounds."""
    raise NotImplementedError("implement strict emulator range guard")
