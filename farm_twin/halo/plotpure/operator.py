"""farm_twin.halo.plotpure.operator

PURPOSE:
    Operational observation operator transforming raw Sentinel-2 L2A tiles into
    plot-level pure canopy cover (fCover), NDVI, and associated observation variance sigma.
    Acts as the primary satellite observation operator for HALO and the EnKF.

SPEC SECTIONS:
    - HALO Technical Model Specification: Section 5.6 (Observation operator).
    - Farm Digital Twin Master Technical Reference: Section 4.3 (Mixed-pixel policy).

UPSTREAM / DOWNSTREAM:
    - Upstream: farm_twin.gis.sentinel (Sentinel-2 L2A ingestion), farm_twin.halo.plotpure.unmixing
    - Downstream: farm_twin.halo.obs_process, farm_twin.assimilation.enkf

MILESTONE: M6 (PlotPure Operational Interface)

WHAT TO CODE:
    1. compute_vegetation_indices(refl_dict: dict[str, float]) -> dict[str, float]
       Computes NDVI, EVI, NDWI, NDMI, SAVI, and fCover from unmixed surface reflectance.
    2. estimate_pure_plot_cover(pixel_patch: NDArray[Any], plot_polygon: Any, unmixing_model: Any) -> tuple[float, float]
       Runs sub-pixel unmixing pipeline on raw satellite patch and returns (fCover, sigma).
"""

from __future__ import annotations

from typing import Any
from numpy.typing import NDArray


def compute_vegetation_indices(
    refl_dict: dict[str, float],
) -> dict[str, float]:
    """PURPOSE: Compute standard multispectral vegetation indices from surface reflectance.
    ARGS:
        refl_dict: dictionary with keys 'B2' (Blue), 'B3' (Green), 'B4' (Red), 'B8' (NIR), 'B11' (SWIR1).
    RETURNS:
        dictionary of computed indices:
            'NDVI': (NIR - Red) / (NIR + Red)
            'EVI': 2.5 * (NIR - Red) / (NIR + 6*Red - 7.5*Blue + 1)
            'fCover': fractional green canopy cover in [0, 1]
    SPEC:
        HALO Section 5.6; Master Ref Section 4.3.
    TEST:
        tests/halo/test_benchmarks.py::test_vegetation_indices
        VARS:
            theta: parameter vector; y: observations; x: state features.
        EQUATIONS:
            NEEDS_SPEC_LOOKUP: compute_vegetation_indices formulation.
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
    # TODO(you): extract red (B4) and nir (B8)
    # TODO(you): compute NDVI and EVI
    # TODO(you): convert NDVI to fCover via empirical conversion
    raise NotImplementedError("HALO:plotpure.operator.compute_vegetation_indices: see docstring")


def estimate_pure_plot_cover(
    pixel_patch: NDArray[Any],
    plot_polygon: Any,
    unmixing_model: Any,
) -> tuple[float, float]:
    """PURPOSE: Transform mixed Sentinel-2 pixels over a small plot into pure fCover and sigma.
    ARGS:
        pixel_patch: (3, 3, Bands) satellite pixel neighborhood enclosing the plot.
        plot_polygon: Shapely polygon of the sub-pixel plot in UTM Zone 43.
        unmixing_model: trained PlotPureUnmixingNetwork instance.
    RETURNS:
        tuple of (pure_fcover: float, sigma: float).
    STEPS:
        1 Compute geometric overlap weights a_ij convolved with PSF.
        2 Feed pixel patch and weights to unmixing_model.
        3 Compute fCover from predicted pure crop reflectance.
        4 Inflate sigma if plot area < 100 m2 per mixed-pixel policy.
        5 Return (pure_fcover, sigma).
    SPEC:
        HALO Section 5.6; Master Ref Section 4.3.
        VARS:
            theta: parameter vector; y: observations; x: state features.
        EQUATIONS:
            NEEDS_SPEC_LOOKUP: estimate_pure_plot_cover formulation.
        CONFIG:
            HaloConfig
        READS:
            farm_twin.halo.types, farm_twin.halo.config
        NOTES:
            Stub implementation; requires neural model weights.
        TEST:
            tests/halo/test_benchmarks.py
    """
    # TODO(you): step 1: compute overlap weights a_ij
    # TODO(you): step 2: run unmixing_model
    # TODO(you): step 3: compute fCover and sigma
    raise NotImplementedError("HALO:plotpure.operator.estimate_pure_plot_cover: see docstring")
