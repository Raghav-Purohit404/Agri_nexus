"""Estimated green-fraction observation from RGB imagery."""

from __future__ import annotations
from typing import Any
from numpy.typing import NDArray

from dataclasses import dataclass
from datetime import datetime

import numpy as np


@dataclass(frozen=True)
class CanopyObservation:
    value: float
    sigma: float
    modality: str
    time: datetime
    provenance: str
    method: str
    must_show: bool = True
    flags: tuple[str, ...] = ("canopy_rgb_unvalidated",)


def estimate_green_fraction(rgb: NDArray[Any], timestamp: datetime) -> CanopyObservation:
    """Estimate fraction of pixels where green exceeds both red and blue channels."""
    image = np.asarray(rgb)
    if image.ndim != 3 or image.shape[2] < 3 or image.shape[0] * image.shape[1] == 0:
        raise ValueError("RGB input must have shape (height, width, >=3)")
    if timestamp.tzinfo is None:
        raise ValueError("timestamp must be timezone-aware")
    channels = image[..., :3].astype(float)
    if not np.isfinite(channels).all():
        raise ValueError("RGB values must be finite")
    red, green, blue = channels[..., 0], channels[..., 1], channels[..., 2]
    fraction = float(np.mean((green > red) & (green > blue)))
    n_pixels = image.shape[0] * image.shape[1]
    sigma = float(np.sqrt(fraction * (1.0 - fraction) / n_pixels))
    return CanopyObservation(fraction, sigma, "RGB", timestamp, "ESTIMATED", "green channel greater than red and blue; binomial standard error")
