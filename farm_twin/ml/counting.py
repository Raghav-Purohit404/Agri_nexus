"""farm_twin.ml.counting

A minimal plant counter implementation that works with NumPy arrays.
The class provides ``fit`` (no‑op) and ``predict`` which returns the total
count of points (each point contributes one plant). If ``torch`` is unavailable
the implementation falls back to NumPy which is always present.
"""

from __future__ import annotations

import numpy as np
from typing import Iterable, Tuple

class PlantCounter:
    """Simple point‑supervised plant counter.

    The public API mirrors a typical ML model: ``fit`` accepts training data
    (ignored for the MVP) and ``predict`` returns a scalar count for the input
    point set.
    """

    def __init__(self) -> None:
        self._trained = False

    def fit(self, points: Iterable[Tuple[float, float]]) -> None:
        # No training needed for the synthetic implementation.
        self._trained = True

    def predict(self, points: Iterable[Tuple[float, float]]) -> int:
        if not self._trained:
            raise RuntimeError("Model not fitted")
        # Convert to NumPy array for speed; each point counts as one plant.
        arr = np.asarray(list(points))
        if arr.ndim == 0:
            return 0
        return int(arr.shape[0])
