"""farm_twin.halo.plotpure.baseline_naive

PURPOSE:
    Naive (un-unmixed) satellite baseline for ablation study A8 and the Figure-1 check:
    Demonstrates that without sub-pixel unmixing, a completely dense green plot (fCover = 1.0)
    filling 74% of a 100 m² Sentinel-2 pixel reads an apparent fCover of only 0.53.

SPEC SECTIONS:
    - HALO Technical Model Specification: Section 1 (Figure 1), Section 8 (Ablation A8).

UPSTREAM / DOWNSTREAM:
    - Upstream: farm_twin.halo.plotpure.geometry
    - Downstream: tests/halo/test_benchmarks.py (Ablation A8)

MILESTONE: M6 (PlotPure Baseline & Ablations)

WHAT TO CODE:
    1. compute_naive_fcover(pixel_refl_red: float, pixel_refl_nir: float) -> float
       Computes raw pixel NDVI and converts directly to apparent fCover without spatial unmixing.
    2. verify_figure_1_check(plot_fill_fraction: float = 0.74) -> dict[str, float]
       Simulates the Figure-1 failure mode: a 74 m² green plot (74% pixel fill) reading 0.53 instead of 1.0.
"""

from __future__ import annotations



def compute_naive_fcover(
    pixel_refl_red: float,
    pixel_refl_nir: float,
) -> float:
    """PURPOSE: Direct NDVI to fCover conversion without unmixing.
    ARGS:
        pixel_refl_red: raw red band reflectance (B4).
        pixel_refl_nir: raw NIR band reflectance (B8).
    RETURNS:
        apparent_fcover: naive uncorrected canopy fraction.
    EQUATIONS:
        NDVI = (NIR - Red) / (NIR + Red)
        fCover_naive = clip((NDVI - NDVI_soil) / (NDVI_veg - NDVI_soil), 0, 1)
    SPEC:
        HALO Section 1 (Figure 1); Section 8 (Ablation A8).
    TEST:
        tests/halo/test_benchmarks.py::test_naive_baseline_figure_1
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
    # TODO(you): compute raw NDVI
    # TODO(you): convert to naive fCover
    raise NotImplementedError("HALO:plotpure.baseline_naive.compute_naive_fcover: see docstring")


def verify_figure_1_check(
    plot_fill_fraction: float = 0.74,
) -> dict[str, float]:
    """PURPOSE: Verify the Figure-1 benchmark check: 74% green plot yields 0.53 naive fCover.
    ARGS:
        plot_fill_fraction: fraction of 100 m2 pixel occupied by plot (default 0.74 = 74.32 m2).
    RETURNS:
        dict with 'true_crop_fcover': 1.0, 'plot_fill': 0.74, 'naive_apparent_fcover': 0.53.
    SPEC:
        HALO Section 1 (Figure 1); Ablation A8.
        VARS:
            theta: parameter vector; y: observations; x: state features.
        EQUATIONS:
            NEEDS_SPEC_LOOKUP: verify_figure_1_check formulation.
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
    # TODO(you): mix pure green crop (fCover=1.0) with bare soil background at 74% fill
    # TODO(you): compute naive fCover
    # TODO(you): assert approx 0.53
    raise NotImplementedError("HALO:plotpure.baseline_naive.verify_figure_1_check: see docstring")
