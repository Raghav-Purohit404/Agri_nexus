"""farm_twin.halo.plotpure.synth_mixtures

PURPOSE:
    Generates synthetic mixed-pixel Sentinel-2 scenes for training the PlotPure unmixing network.
    Synthesizes linear spectral mixtures of pure crop endmembers, bare soil, and field borders
    for smallholder plots between 55 m² and 125 m² with random sub-pixel offsets.

SPEC SECTIONS:
    - HALO Technical Model Specification: Section 5.6 (Synthetic training mixtures).

UPSTREAM / DOWNSTREAM:
    - Upstream: farm_twin.halo.plotpure.geometry
    - Downstream: farm_twin.halo.plotpure.unmixing, farm_twin.halo.plotpure.operator

MILESTONE: M6 (PlotPure Training Data)

WHAT TO CODE:
    1. sample_random_plot_geometry(area_m2_range: tuple[float, float] = (55.0, 125.0), rng: np.random.Generator = None) -> Any
       Generates realistic random polygon (rectangular or trapezoidal) of area in [55, 125] m².
    2. mix_spectral_pixels(pure_crop_refl: NDArray[Any], bg_refl: NDArray[Any], a_ij: NDArray[Any], noise_sigma: float = 0.02) -> NDArray[Any]
       Simulates mixed satellite pixel reflectance vector y_i = sum_j a_ij rho_j + eps_i.
"""

from __future__ import annotations

from typing import Any
import numpy as np
from numpy.typing import NDArray


def sample_random_plot_geometry(
    area_m2_range: tuple[float, float] = (55.0, 125.0),
    rng: np.random.Generator | None = None,
) -> Any:
    """PURPOSE: Generate a synthetic plot polygon within pilot area bounds (55-125 m2).
    ARGS:
        area_m2_range: min and max plot area in m2 (default (55.0, 125.0)).
        rng: numpy Generator instance.
    RETURNS:
        Shapely Polygon object positioned with random sub-pixel centroid offset.
    SPEC:
        HALO Section 5.6.
        VARS:
            theta: parameter vector; y: observations; x: state features.
        EQUATIONS:
            NEEDS_SPEC_LOOKUP: sample_random_plot_geometry formulation.
        STEPS:
            1 Validate inputs.
            2 Execute forward transformation.
            3 Return result.
        CONFIG:
            HaloConfig
        READS:
            farm_twin.halo.types, farm_twin.halo.config
        NOTES:
            Stub implementation; requires neural model weights.
        TEST:
            tests/halo/test_benchmarks.py
    """
    # TODO(you): sample target area in [55, 125] m2
    # TODO(you): sample aspect ratio (e.g. 1.5 to 3.0)
    # TODO(you): sample sub-pixel translation (dx, dy) in [0, 10] m
    # TODO(you): construct and return polygon
    raise NotImplementedError("HALO:plotpure.synth_mixtures.sample_random_plot_geometry: see docstring")


def mix_spectral_pixels(
    pure_crop_refl: NDArray[Any],
    bg_refl: NDArray[Any],
    a_ij: NDArray[Any],
    noise_sigma: float = 0.02,
) -> NDArray[Any]:
    """PURPOSE: Linear spectral mixing equation over Sentinel-2 bands (B2, B3, B4, B8, B11, B12).
    ARGS:
        pure_crop_refl: (Bands,) pure crop reflectance vector.
        bg_refl: (Bands,) surrounding bare soil / dry vegetation reflectance.
        a_ij: scalar fraction in [0, 1] of pixel covered by target plot.
        noise_sigma: sensor radiometric noise standard deviation.
    RETURNS:
        y_obs: (Bands,) observed mixed pixel surface reflectance.
    EQUATIONS:
        y_i = a_ij * rho_crop + (1 - a_ij) * rho_bg + eps_i, eps_i ~ Normal(0, sigma^2)
    SPEC:
        HALO Section 5.6.
    TEST:
        tests/halo/test_benchmarks.py::test_spectral_mixing
        VARS:
            theta: parameter vector; y: observations; x: state features.
        STEPS:
            1 Validate inputs.
            2 Execute forward transformation.
            3 Return result.
        CONFIG:
            HaloConfig
        READS:
            farm_twin.halo.types, farm_twin.halo.config
        NOTES:
            Stub implementation; requires neural model weights.
    """
    # TODO(you): compute linear combination a_ij * rho_crop + (1 - a_ij) * rho_bg
    # TODO(you): add Gaussian radiometric noise
    # TODO(you): clamp to valid reflectance [0, 1]
    raise NotImplementedError("HALO:plotpure.synth_mixtures.mix_spectral_pixels: see docstring")
