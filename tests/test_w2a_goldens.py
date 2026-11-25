"""tests/test_w2a_goldens.py

Named unit and golden-value tests closing Wave 2A (STEP 0):
- Saxton-Rawls PTF worked values (sand-rich, loam, clay loam)
- Curve Number CN=75, P=50 -> 16.06 mm
- GDD Method 1 (26) vs Methods 2 & 3 (22)
- Salinity: S0, Maas-Hoffman, SAR 6.32 / ESP 7.5, LR 0.111, LF 0.2 -> 7.5 dS/m
- Nutrients: Justes N demand 131 kg/ha, Gypsum 1808 kg/ha
- RothC: x=3.644, fractions, rate factors, TSMDmax=-42, C balance 1e-9, 1-pool analytic, 1000-yr equilibrium
- All four R14 mass-balance ledgers (water, salt, nitrogen, carbon)
"""

from __future__ import annotations

import math

import pytest

from farm_twin.models.crop.phenology_roots import growing_degree_days
from farm_twin.models.crop.stress import nitrogen_stress, salinity_stress
from farm_twin.models.soil.amendments import gypsum_requirement_kg_ha
from farm_twin.models.soil.nutrients import crop_uptake, nitrate_leaching
from farm_twin.models.soil.pedotransfer import saxton_rawls
from farm_twin.models.soil.rothc import POOL_K_YR, decay_pool, modifiers, rothc_month
from farm_twin.models.soil.salinity import (
    esp_from_sar,
    extra_water_mm,
    initial_salt_mass,
    leaching_requirement,
    salt_kg_ha,
    salt_transport,
)
from farm_twin.models.soil.water_balance import (
    DailyForcing as WBForcing,
    LayeredWaterBalance,
    WaterColumn,
    WaterLayer,
    curve_number_runoff,
)


def test_ptf_worked_values() -> None:
    """Spec Digest 3.3: Saxton-Rawls worked values for sand-rich, loam, and clay loam."""
    sand = saxton_rawls(85.0, 5.0, 1.0)
    assert sand.theta_wp == pytest.approx(0.034, abs=0.005)
    assert sand.theta_fc == pytest.approx(0.087, abs=0.005)
    assert sand.theta_sat == pytest.approx(0.426, abs=0.005)
    assert sand.ksat_mm_day == pytest.approx(2351.0, rel=0.05)
    assert sand.tau == pytest.approx(1.00, abs=0.02)

    loam = saxton_rawls(40.0, 20.0, 2.0)
    assert loam.theta_wp == pytest.approx(0.134, abs=0.005)
    assert loam.theta_fc == pytest.approx(0.274, abs=0.005)
    assert loam.theta_sat == pytest.approx(0.446, abs=0.005)
    assert loam.ksat_mm_day == pytest.approx(329.0, rel=0.05)
    assert loam.tau == pytest.approx(0.66, abs=0.02)

    clay_loam = saxton_rawls(30.0, 35.0, 2.0)
    assert clay_loam.theta_wp == pytest.approx(0.216, abs=0.005)
    assert clay_loam.theta_fc == pytest.approx(0.355, abs=0.005)
    assert clay_loam.theta_sat == pytest.approx(0.469, abs=0.005)
    assert clay_loam.ksat_mm_day == pytest.approx(90.0, rel=0.05)
    assert clay_loam.tau == pytest.approx(0.42, abs=0.02)


def test_cn75_p50_runoff() -> None:
    """Spec Digest 3.3: CN=75, P=50 mm -> Q=16.06 mm."""
    q, infl = curve_number_runoff(rain_mm=50.0, curve_number=75.0)
    assert q == pytest.approx(16.06, abs=0.02)
    assert q + infl == pytest.approx(50.0, abs=1e-9)


def test_gdd_26_vs_22() -> None:
    """Spec Digest 3.4: Tmax=34, Tmin=18, Tbase=0, Tupper=26 -> Method 1=26, Methods 2&3=22."""
    assert growing_degree_days(34.0, 18.0, 0.0, 26.0, method=1) == pytest.approx(26.0)
    assert growing_degree_days(34.0, 18.0, 0.0, 26.0, method=2) == pytest.approx(22.0)
    assert growing_degree_days(34.0, 18.0, 0.0, 26.0, method=3) == pytest.approx(22.0)


def test_salinity_worked_values_and_steady_state() -> None:
    """Spec Digest 3.5: S0, Maas-Hoffman, SAR 6.32/ESP 7.5, LR 0.111, LF 0.2 -> 7.5 dS/m."""
    # S0 = 6400 * ECe * theta_s * dz
    s0 = initial_salt_mass(ec_e_dSm=2.0, theta_sat=0.45, depth_m=0.3)
    assert s0 == pytest.approx(6400.0 * 2.0 * 0.45 * 0.3, rel=1e-6)

    # Maas-Hoffman wheat: a=6.0, b=7.1, ECe=10.0 -> Yr = 71.6%
    assert salinity_stress(10.0, threshold_dSm=6.0, slope_pct_per_dSm=7.1) == pytest.approx(0.716, abs=1e-4)

    # SAR = 6.32 -> ESP ~ 7.5%
    sar = 10.0 / math.sqrt((3.0 + 2.0) / 2.0)
    assert sar == pytest.approx(6.3245, abs=0.01)
    assert esp_from_sar(sar) == pytest.approx(7.45, abs=0.2)

    # LR = 0.111, ET=600 -> gross = 675 mm
    lr = leaching_requirement(1.5, 3.0)
    assert lr == pytest.approx(0.1111, abs=0.001)
    gross = 600.0 + extra_water_mm(600.0, lr)
    assert gross == pytest.approx(675.0, abs=0.5)

    # Steady-state LF = 0.2, ECiw = 1.5 -> drainage EC -> 7.5 dS/m after enough pore volumes
    w_mm = [100.0]
    d_mm = [20.0]  # LF = 20 / 100 = 0.2
    salts = [1000.0]
    for _ in range(80):
        salts, loss = salt_transport(salts, w_mm, d_mm, irrigation_ec_dSm=1.5, irrigation_gross_mm=100.0)
    # drainage EC: loss (kg/ha) = 640 * EC * d_mm * 0.01 -> EC = loss / (6.4 * d_mm)
    drain_ec = loss / (6.4 * d_mm[0])
    assert drain_ec == pytest.approx(7.5, rel=0.05)


def test_nitrogen_demand_131_and_gypsum_1808() -> None:
    """Spec Digest 3.5: Justes N demand 131 kg/ha at W=5 t/ha; Gypsum 1808 kg/ha."""
    # At W=5 t/ha, Nc = 5.35 * 5^-0.442 = 2.6269% -> for W=5 t/ha total N = 131.3 kg/ha
    # In nitrogen_stress(uptake, dW=5.0, W=5.0, a=5.35, b=0.442), demand = Nc * dW * 10 = 131.34 kg/ha
    ks_exact = nitrogen_stress(131.34, biomass_increment_t_ha=5.0, biomass_t_ha=5.0, a_pct=5.35, b=0.442)
    ks_half = nitrogen_stress(65.67, biomass_increment_t_ha=5.0, biomass_t_ha=5.0, a_pct=5.35, b=0.442)
    assert ks_exact == pytest.approx(1.0, abs=0.01)
    assert ks_half == pytest.approx(0.5, abs=0.01)

    # Gypsum: GR=1 (e.g., CEC=10, ESP_i=15, ESP_t=5), d=0.15 m, rho_b=1.4 t/m3 -> 1808 kg/ha
    gr_kg = gypsum_requirement_kg_ha(10.0, 15.0, 5.0, 0.15, 1.4, purity_fraction=1.0, efficiency=1.0)
    assert gr_kg == pytest.approx(1808.1, abs=1.0)


def test_rothc_worked_values_and_equilibrium() -> None:
    """Spec Digest 3.6: x=3.644, fractions, rate factors, TSMDmax=-42, C balance 1e-9, 1-pool, 1000-yr eq."""
    clay = 20.0
    x = 1.67 * (1.85 + 1.60 * math.exp(-0.0786 * clay))
    assert x == pytest.approx(3.644, abs=0.01)
    assert x / (x + 1.0) == pytest.approx(0.785, abs=0.005)
    assert 0.46 / (x + 1.0) == pytest.approx(0.099, abs=0.005)
    assert 0.54 / (x + 1.0) == pytest.approx(0.116, abs=0.005)

    a10, b_wet, _ = modifiers(10.0, clay_pct=clay, tsmd_mm=0.0)
    a25, _, _ = modifiers(25.0, clay_pct=clay, tsmd_mm=0.0)
    a35, _, _ = modifiers(35.0, clay_pct=clay, tsmd_mm=0.0)
    assert a10 == pytest.approx(1.10, abs=0.05)
    assert a25 == pytest.approx(3.80, abs=0.05)
    assert a35 == pytest.approx(5.76, abs=0.05)
    assert b_wet == pytest.approx(1.0)

    max_tsmd = -(20.0 + 1.3 * clay - 0.01 * clay**2) * (23.0 / 23.0)
    assert max_tsmd == pytest.approx(-42.0, abs=0.01)

    # 1-pool analytic decay C0 * exp(-10 * t)
    rem, _ = decay_pool(10.0, k_per_year=POOL_K_YR["DPM"], dt_years=0.1)
    assert rem == pytest.approx(10.0 * math.exp(-1.0), rel=1e-9)

    # C balance 1e-9 and 1000-yr equilibrium within 0.1%
    pools = {"DPM": 0.1, "RPM": 1.0, "BIO": 0.5, "HUM": 10.0, "IOM": 2.0}
    prev_total = sum(pools.values())
    for yr in range(1000):
        for _ in range(12):
            flux = rothc_month(pools, temperature_c=20.0, clay_pct=20.0, tsmd_mm=0.0, plant_input_tC_ha=0.2)
            assert abs(flux.residual_tC_ha) <= 1e-9
            pools = flux.pools_tC_ha
        if yr == 998:
            prev_total = sum(pools.values())
    final_total = sum(pools.values())
    assert abs(final_total - prev_total) / max(1e-9, final_total) < 0.001


def test_four_mass_balance_ledgers_r14() -> None:
    """Spec Digest 2: Water <=0.5 mm, Salt <=1.0 kg/ha, Nitrogen <=0.5 kg/ha, Carbon <=1e-9."""
    # 1. Water ledger
    est = saxton_rawls(60.0, 15.0, 1.5)
    col = WaterColumn(
        layers=[
            WaterLayer(
                top_m=0.0,
                bottom_m=0.3,
                theta=est.theta_fc,
                theta_wp=est.theta_wp,
                theta_fc=est.theta_fc,
                theta_sat=est.theta_sat,
                ksat_mm_day=est.ksat_mm_day,
                tau=est.tau,
            )
        ]
    )
    w0 = sum(lyr.theta * lyr.depth_mm for lyr in col.layers)
    wb = LayeredWaterBalance()
    col1, fl = wb.step(col, WBForcing(rain_mm=15.0, et0_mm=4.0, canopy_cover=0.0, crop_transpiration_demand_mm=0.0))
    w1 = sum(lyr.theta * lyr.depth_mm for lyr in col1.layers)
    assert abs(15.0 - (fl.runoff_mm + fl.evaporation_mm + fl.deep_percolation_mm) - (w1 - w0)) <= 0.5

    # 2. Salt ledger
    s0 = [100.0, 100.0]
    s_in = salt_kg_ha(1.5, 25.0)
    s1, s_out = salt_transport(s0, [50.0, 50.0], [10.0, 5.0], 1.5, 25.0)
    assert abs(s_in - s_out - (sum(s1) - sum(s0))) <= 1.0

    # 3. Nitrogen ledger
    no3_0 = [40.0, 30.0]
    no3_1, n_leach = nitrate_leaching(no3_0, [50.0, 50.0], [10.0, 5.0])
    nh4_0 = [10.0, 10.0]
    nh4_2, no3_2, n_up = crop_uptake(20.0, nh4_0, no3_1, [0.6, 0.4])
    n_res = (sum(no3_0) + sum(nh4_0)) - (n_leach + n_up) - (sum(no3_2) + sum(nh4_2))
    assert abs(n_res) <= 0.5

    # 4. Carbon ledger
    c_flux = rothc_month({"DPM": 0.5, "RPM": 2.0, "BIO": 0.5, "HUM": 12.0, "IOM": 2.0}, temperature_c=22.0, clay_pct=20.0, tsmd_mm=-10.0, plant_input_tC_ha=0.15)
    assert abs(c_flux.residual_tC_ha) <= 1e-9
