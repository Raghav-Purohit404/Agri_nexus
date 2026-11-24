"""tests/test_spacing.py

Unit tests for plant spacing taxonomy (C1-C14), CropSpacingProfile, Initial Canopy Cover (CC0),
planting point generation in polygons, Holliday & Duncan yield-density responses,
and farmer stake-out sheets (Wave W1-B).
"""

from __future__ import annotations

import pytest

from farm_twin.spacing.taxonomy import CropGeometryCategory, get_crop_geometry_category
from farm_twin.spacing.profile import CropSpacingProfile, SPACING_LIBRARY
from farm_twin.spacing.engine import (
    PlantingGridEngine,
    InfeasibleStandError,
    calculate_border_fraction,
)
from farm_twin.spacing.density import (
    holliday_yield,
    holliday_economic_optimum_density,
    duncan_yield,
)
from farm_twin.spacing.stakeout import generate_stakeout_sheet


def test_crop_geometry_taxonomy_c1_c14() -> None:
    """Taxonomy covers all 14 crop geometry categories C1 to C14."""
    categories = list(CropGeometryCategory)
    assert len(categories) == 14
    assert CropGeometryCategory.C1_CLOSE_ROW_CEREALS.value == "C1"
    assert CropGeometryCategory.C14_PERENNIAL_PLANTATION.value == "C14"

    # Verify lookups for Jodhpur & Indian pilot crops
    assert get_crop_geometry_category("wheat") == CropGeometryCategory.C1_CLOSE_ROW_CEREALS
    assert get_crop_geometry_category("sorghum") == CropGeometryCategory.C2_WIDE_ROW_CEREALS
    assert get_crop_geometry_category("pearl_millet") == CropGeometryCategory.C2_WIDE_ROW_CEREALS
    assert get_crop_geometry_category("chickpea") == CropGeometryCategory.C3_PULSES
    assert get_crop_geometry_category("mustard") == CropGeometryCategory.C4_OILSEEDS
    assert get_crop_geometry_category("cotton") == CropGeometryCategory.C5_FIBRE
    assert get_crop_geometry_category("tomato") == CropGeometryCategory.C6_SOLANACEOUS
    assert get_crop_geometry_category("watermelon") == CropGeometryCategory.C7_CUCURBITS
    assert get_crop_geometry_category("potato") == CropGeometryCategory.C8_ROOT_TUBER
    assert get_crop_geometry_category("fenugreek") == CropGeometryCategory.C9_LEAFY
    assert get_crop_geometry_category("cumin") == CropGeometryCategory.C10_SPICES
    assert get_crop_geometry_category("pomegranate") == CropGeometryCategory.C11_ORCHARD
    assert get_crop_geometry_category("khejri") == CropGeometryCategory.C12_AGROFORESTRY
    assert get_crop_geometry_category("lucerne") == CropGeometryCategory.C13_FODDER


def test_crop_spacing_profile_densities_and_cc0() -> None:
    """Theoretical densities and CC0 match Spec Digest §3.7 values."""
    # Sorghum: row 0.45m, plant 0.15m -> ~148,148 plants/ha
    sorghum_prof = SPACING_LIBRARY["sorghum"]
    rho_sorghum = sorghum_prof.calculate_density(row_spacing_m=0.45, plant_spacing_m=0.15)
    assert pytest.approx(rho_sorghum, rel=1e-3) == 148148.15

    # Cotton: row 0.90m, plant 0.225m -> ~49,383 plants/ha
    cotton_prof = SPACING_LIBRARY["cotton"]
    rho_cotton = cotton_prof.calculate_density(row_spacing_m=0.90, plant_spacing_m=0.225)
    assert pytest.approx(rho_cotton, rel=1e-3) == 49382.72

    # Potato: row 0.60m, plant 0.20m -> ~83,333 plants/ha
    potato_prof = SPACING_LIBRARY["potato"]
    rho_potato = potato_prof.calculate_density(row_spacing_m=0.60, plant_spacing_m=0.20)
    assert pytest.approx(rho_potato, rel=1e-3) == 83333.33

    # Triangular planting density check: rho = 11547 / s^2
    tri_density = CropSpacingProfile.calculate_triangular_density(spacing_m=1.0)
    assert pytest.approx(tri_density, abs=0.5) == 11547.0

    # CC0 calculation: CC0 = rho * seed_cover(cm2) * 1e-8
    # Sorghum seed_cover = 6.5 cm2 -> CC0 = 148148.15 * 6.5 * 1e-8 = 0.00963
    cc0_sorghum = sorghum_prof.calculate_initial_canopy_cover(rho_sorghum)
    assert pytest.approx(cc0_sorghum, rel=1e-2) == 0.00963


def test_border_fraction_unit_check() -> None:
    """Border fraction matches Spec Digest §3.7 worked unit check (23.3%)."""
    # 20 ft x 40 ft = 6.096 m x 12.192 m, border setback 0.5 m
    w_m = 20.0 * 0.3048
    l_m = 40.0 * 0.3048
    b_m = 0.50
    f_border = calculate_border_fraction(w_m, l_m, b_m)
    assert pytest.approx(f_border, abs=0.005) == 0.233


def test_holliday_yield_and_economic_optimum() -> None:
    """Holliday yield response and rho* match Spec Digest §3.7 unit check."""
    # Unit check: alpha = 0.5, beta = 0.01, P = 20, c_plant = 0.4 -> rho* = 450, Y = 90
    alpha = 0.5
    beta = 0.01
    price = 20.0
    c_plant = 0.40

    rho_opt = holliday_economic_optimum_density(alpha=alpha, beta=beta, price=price, c_plant=c_plant)
    assert pytest.approx(rho_opt, abs=1e-4) == 450.0

    y_opt = holliday_yield(rho_opt, alpha=alpha, beta=beta)
    assert pytest.approx(y_opt, abs=1e-4) == 90.0


def test_duncan_yield_evaluation() -> None:
    """Duncan parabolic yield response Y = rho * exp(a - b * rho)."""
    # At rho = 0, Y = 0
    assert duncan_yield(0.0, a=2.0, b=0.005) == 0.0
    # At positive density
    y = duncan_yield(100.0, a=2.0, b=0.005)
    assert y > 0.0


def test_planting_grid_engine_points_and_feasibility() -> None:
    """PlantingGridEngine generates coordinates and enforces feasibility rule (<2 rows or <4/row)."""
    engine = PlantingGridEngine()
    # 10m x 10m plot with 1.0m row spacing and 0.5m plant spacing, 0.5m border setback
    points, info = engine.generate_grid(
        polygon_coords=[(0.0, 0.0), (10.0, 0.0), (10.0, 10.0), (0.0, 10.0)],
        row_spacing_m=1.0,
        plant_spacing_m=0.5,
        border_setback_m=0.5,
    )
    assert len(points) > 0
    assert info["num_rows"] >= 2
    assert info["plants_per_row"] >= 4

    # Test infeasible stand (< 2 full rows) in tiny narrow plot
    with pytest.raises(InfeasibleStandError, match="Stand rejected"):
        engine.generate_grid(
            polygon_coords=[(0.0, 0.0), (1.2, 0.0), (1.2, 2.0), (0.0, 2.0)],
            row_spacing_m=1.5,
            plant_spacing_m=1.0,
            border_setback_m=0.4,
        )


def test_stakeout_sheet_generation() -> None:
    """generate_stakeout_sheet produces farmer-friendly instructions in local units."""
    sheet = generate_stakeout_sheet(
        crop_name="Cumin (Jeera)",
        plot_name="Plot 1 (800 sq ft)",
        area_m2=74.32,
        row_spacing_m=0.30,
        plant_spacing_m=0.10,
        border_setback_m=0.30,
        total_plants=2200,
        display_unit="feet_inches",
    )
    assert "Cumin" in sheet.crop_name
    assert sheet.row_spacing_display != ""
    assert sheet.plant_spacing_display != ""
    assert sheet.total_plants == 2200
    assert "feet" in sheet.row_spacing_display or "in" in sheet.row_spacing_display
