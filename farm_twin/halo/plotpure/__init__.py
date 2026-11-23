"""farm_twin.halo.plotpure

PlotPure sub-package:
Physics-informed, amortized sub-pixel observation operator for Sentinel-2 satellite imagery.
Unmixes pure crop reflectance and canopy cover from mixed sub-pixel plots (55–125 m²).
"""

from __future__ import annotations

__all__ = [
    "baseline_naive",
    "geometry",
    "operator",
    "synth_mixtures",
    "temporal_prior",
    "unmixing",
]
