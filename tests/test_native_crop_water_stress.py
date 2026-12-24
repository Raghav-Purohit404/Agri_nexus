import pytest

from farm_twin.models.soil.water_balance import WaterLayer, root_zone_water


def test_root_depth_limits_transpiration_extraction() -> None:
    from farm_twin.models.soil.water_balance import DailyForcing, LayeredWaterBalance, WaterColumn

    layers = [
        WaterLayer(top_m=i * 0.2, bottom_m=(i + 1) * 0.2, theta=0.22, theta_wp=0.10,
                   theta_fc=0.22, theta_sat=0.41, ksat_mm_day=1200, tau=0.78)
        for i in range(2)
    ]
    result, flux = LayeredWaterBalance().step(
        WaterColumn(layers=layers), DailyForcing(crop_transpiration_demand_mm=100, root_depth_m=0.2)
    )
    assert flux.transpiration_mm == pytest.approx(24)
    assert result.layers[1].theta == pytest.approx(0.22)


def test_stress_uses_wetter_of_topsoil_and_root_zone() -> None:
    from farm_twin.models.crop.stress import effective_depletion_fraction

    layers = [
        WaterLayer(top_m=0, bottom_m=0.3, theta=0.22, theta_wp=0.10, theta_fc=0.22,
                   theta_sat=0.41, ksat_mm_day=1200, tau=0.78),
        WaterLayer(top_m=0.3, bottom_m=0.9, theta=0.10, theta_wp=0.10, theta_fc=0.22,
                   theta_sat=0.41, ksat_mm_day=1200, tau=0.78),
    ]
    assert root_zone_water(layers, 0.9).depletion_mm > 0
    assert effective_depletion_fraction(layers, 0.9, 0.3) == 0


def test_transpiration_coefficient_ages_after_five_days() -> None:
    from farm_twin.models.crop.transpiration_biomass_hi import aged_crop_coefficient

    assert aged_crop_coefficient(1.1, 0.15, 5, 0.9, 350) == 1.1
    assert aged_crop_coefficient(1.1, 0.15, 15, 0.9, 384) == pytest.approx(
        (1.1 - 0.0135) * (1 - 0.05 * (384 - 369.41) / (550 - 369.41))
    )


def test_stressed_canopy_resumes_growth_after_rewatering() -> None:
    from farm_twin.models.crop.canopy import cc_stressed_growth

    stressed = cc_stressed_growth(0.1, 0.005, 0.96, 0.05, 0.3, 40, 130)
    recovered = cc_stressed_growth(stressed, 0.005, 0.96, 0.05, 1, 41, 130)
    assert 0.1 < stressed < recovered < 0.96


def test_transpiration_declines_with_green_canopy() -> None:
    from farm_twin.models.crop.transpiration_biomass_hi import transpiration_potential

    full = transpiration_potential(1.1, 0.8, 4)
    declining = transpiration_potential(1.1, 0.4, 4, peak_cover=0.8, decline_exponent=1)
    assert declining == pytest.approx(transpiration_potential(1.1, 0.4, 4) / 2)
    assert full > declining


def test_smt_accounts_for_expected_water_fluxes_and_rain() -> None:
    from farm_twin.models.crop.aquacrop_native import irrigation_depletion

    assert irrigation_depletion(20, 3, 2, 10, 1, 0) == 16
    assert irrigation_depletion(20, 3, 2, 10, 1, 4) == 12


def test_reference_smt_zone_at_curve_number_boundary() -> None:
    from farm_twin.models.crop.aquacrop_native import reference_smt_depth

    layers = [WaterLayer(top_m=i * 0.2, bottom_m=(i + 1) * 0.2, theta=0.22, theta_wp=0.10,
                         theta_fc=0.22, theta_sat=0.41, ksat_mm_day=1200, tau=0.78) for i in range(3)]
    assert reference_smt_depth(layers, 0.3) == pytest.approx(0.4)
    assert reference_smt_depth(layers, 0.31) == pytest.approx(0.31)


def test_infiltration_transmits_water_through_wet_compartment() -> None:
    from farm_twin.models.soil.water_balance import infiltrate_compartments

    layers = [WaterLayer(top_m=i * 0.2, bottom_m=(i + 1) * 0.2, theta=0.25, theta_wp=0.10,
                         theta_fc=0.22, theta_sat=0.41, ksat_mm_day=1200, tau=0.78) for i in range(2)]
    result, deep, surface = infiltrate_compartments(layers, 5)
    assert result[0].theta > layers[0].theta
    assert deep > 0
    assert sum(x.theta * x.depth_mm for x in result) + deep + surface == pytest.approx(105)


def test_evaporation_uses_adjusted_green_cover() -> None:
    from farm_twin.models.soil.water_balance import canopy_evaporation_potential

    expected = 1.1 * (1 - (1.72 * 0.5 - 0.5**2 + 0.3 * 0.5**3)) * 4
    assert canopy_evaporation_potential(0.5, 4) == pytest.approx(expected)
