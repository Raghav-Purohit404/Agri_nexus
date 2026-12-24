"""Point-supervised density-map interface with a NumPy reference integrator.

Training is intentionally NOT RUN unless a permissive trained backbone and
weights are supplied by an application deployment.
"""

from __future__ import annotations
from typing import Any
from numpy.typing import NDArray

from collections.abc import Callable, Sequence

import numpy as np


def gaussian_point_target(
    points_xy: Sequence[tuple[float, float]],
    image_shape: tuple[int, int],
    *,
    sigma_px: float,
) -> NDArray[Any]:
    """Render normalized Gaussian point targets whose integral equals point count."""
    height, width = image_shape
    if height <= 0 or width <= 0 or sigma_px <= 0 or not np.isfinite(sigma_px):
        raise ValueError("image dimensions and sigma_px must be positive and finite")
    yy, xx = np.mgrid[0:height, 0:width]
    density = np.zeros((height, width), dtype=np.float64)
    for x, y in points_xy:
        if not np.isfinite(x) or not np.isfinite(y) or not (0 <= x < width and 0 <= y < height):
            raise ValueError("point lies outside the image or is non-finite")
        kernel = np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (2.0 * sigma_px**2))
        kernel_sum = float(kernel.sum())
        if kernel_sum <= 0:
            raise ValueError("point target kernel has zero mass")
        density += kernel / kernel_sum
    return density


def gaussian_density_loss(predicted: NDArray[Any], target: NDArray[Any]) -> float:
    """Mean-squared error over aligned point-supervised density maps."""
    pred = np.asarray(predicted, dtype=float)
    truth = np.asarray(target, dtype=float)
    if pred.shape != truth.shape or pred.ndim != 2:
        raise ValueError("predicted and target density maps must be aligned 2D arrays")
    if not np.isfinite(pred).all() or not np.isfinite(truth).all():
        raise ValueError("density maps must be finite")
    return float(np.mean((pred - truth) ** 2))


def integrate_density_map(density_map: NDArray[Any]) -> float:
    """Integrate a non-negative density map into an estimated plant count."""
    density = np.asarray(density_map, dtype=float)
    if density.ndim != 2 or not np.isfinite(density).all() or (density < 0).any():
        raise ValueError("density map must be a finite non-negative 2D array")
    return float(density.sum())


class PlantCounter:
    """Inference wrapper around an injected density-map predictor."""

    def __init__(self, density_predictor: Callable[[NDArray[Any]], NDArray[Any]] | None = None) -> None:
        self._predictor = density_predictor
        self.training_status = "NOT RUN"

    def predict_density(self, image: NDArray[Any]) -> NDArray[Any]:
        if self._predictor is None:
            raise RuntimeError("training NOT RUN: supply a permissive trained density-map predictor")
        result = np.asarray(self._predictor(np.asarray(image)), dtype=float)
        if result.ndim != 2 or not np.isfinite(result).all() or (result < 0).any():
            raise ValueError("density predictor must return a finite non-negative 2D map")
        return result

    def predict_count(self, density_map_or_image: NDArray[Any]) -> float:
        array = np.asarray(density_map_or_image)
        density = array if array.ndim == 2 and array.dtype.kind in "fc" else self.predict_density(array)
        return integrate_density_map(density)
