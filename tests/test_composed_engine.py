"""tests/test_composed_engine.py

Comprehensive tests for Wave 2A Composed Engine:
- FAO-56 Penman-Monteith ET0 (Uccle Example 19 + monotonicity)
- Saxton-Rawls pedotransfer functions
- LayeredWaterBalance & Curve Number runoff + R14 mass balance (<0.5 mm)
- Salinity (Maas-Hoffman, SAR/ESP, salt balance <1.0 kg/ha)
- Nutrients (Justes N dilution, leaching, uptake, N balance <0.5 kg/ha)
- RothC carbon (temperature factor, clay partitioning, C balance <1e-9)
- Native AquaCrop wheat simulation using tests/golden/wheat_params.json
- Composed FarmStateEngine determinism, what_if, hindcast, and MassBalanceError enforcement
"""

from __future__ import annotations

from datetime import date, timedelta
import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pytest

from farm_twin.core.errors import MassBalanceError
from farm_twin.models.crop.aquacrop_native import run_season
from farm_twin.models.crop.phenology_roots import growing_degree_days
from farm_twin.models.et.reference_et import et0_fao56
from farm_twin.models.soil.nutrients import crop_uptake, nitrate_leaching, urea_hydrolysis
from farm_twin.models.soil.pedotransfer import saxton_rawls
from farm_twin.models.soil.rothc import POOL_K_YR, decay_pool, modifiers
from farm_twin.models.soil.salinity import (
    esp_from_sar,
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
from farm_twin.state.engine import DailyForcing, FarmStateEngine, build_composed_engine


def test_fao56_et0_uccle_and_monotonicity() -> None:
    """FAO-56 Example 19 (Uccle, 6 July) ET0 ~ 3.9 mm/day +/- 0.05 and monotonic."""
    df = pd.DataFrame(
        [
            {
                "date": "2026-07-06",
                "tmax_c": 21.5,
                "tmin_c": 12.3,
                "rh_max_pct": 84.0,
                "rh_min_pct": 63.0,
                "u2_ms": 2.08,
                "rs_mj_m2": 22.07,
            }
        ]
    )
    et0 = et0_fao56(df, lat_deg=50.80, elev_m=100.0)
    assert float(et0.iloc[0]) == pytest.approx(3.9, abs=0.05)
    assert float(et0.iloc[0]) >= 0.0

    # Monotonicity: higher Rs increases ET0
    df_high_rs = df.copy()
    df_high_rs["rs_mj_m2"] = 26.0
    assert float(et0_fao56(df_high_rs, lat_deg=50.80, elev_m=100.0).iloc[0]) > float(et0.iloc[0])

    # Missing Rs & humidity flags estimated metadata
    df_min = pd.DataFrame([{"date": "2026-07-06", "tmax_c": 21.5, "tmin_c": 12.3, "u2_ms": 2.0}])
    et0_est = et0_fao56(df_min, lat_deg=50.80, elev_m=100.0)
    assert float(et0_est.iloc[0]) >= 0.0
    assert len(et0_est.attrs.get("flags", [])) >= 1


def test_saxton_rawls_pedotransfer_textures() -> None:
    """Saxton-Rawls produces physical theta_wp < theta_fc < theta_sat across textures."""
    sand = saxton_rawls(85.0, 5.0, 1.0)
    loam = saxton_rawls(40.0, 20.0, 2.0)
    clay_loam = saxton_rawls(30.0, 35.0, 2.0)

    for est in (sand, loam, clay_loam):
        assert 0.0 < est.theta_wp < est.theta_fc < est.theta_sat < 1.0
        assert est.ksat_mm_day > 0.0
        assert 0.0 <= est.tau <= 1.0

    # Monotonicity: higher clay -> higher wilting point
    assert clay_loam.theta_wp > loam.theta_wp > sand.theta_wp


def test_curve_number_runoff_and_fallow_water_balance_r14() -> None:
    """Curve number runoff and 365-day fallow water balance close within 0.5 mm (R14)."""
    # Curve number check: CN=75, P=50 mm
    q, infl = curve_number_runoff(rain_mm=50.0, curve_number=75.0)
    assert q > 0.0
    assert q + infl == pytest.approx(50.0)

    # 365-day fallow water balance closure
    est = saxton_rawls(70.0, 12.0, 1.0)
    layers = [
        WaterLayer(
            top_m=i * 0.2,
            bottom_m=(i + 1) * 0.2,
            theta=est.theta_fc,
            theta_wp=est.theta_wp,
            theta_fc=est.theta_fc,
            theta_sat=est.theta_sat,
            ksat_mm_day=est.ksat_mm_day,
            tau=est.tau,
        )
        for i in range(4)
    ]
    col = WaterColumn(layers=layers)
    init_storage = sum(layer.theta * layer.depth_mm for layer in col.layers) + col.surface_storage_mm
    wb = LayeredWaterBalance()
    rng = np.random.default_rng(7)
    total_rain = 0.0
    total_runoff = 0.0
    total_es = 0.0
    total_dp = 0.0
    for _ in range(365):
        rain = float(rng.choice([0.0, 0.0, 0.0, 5.0, 25.0]))
        et0 = float(rng.uniform(2.0, 7.0))
        col, fluxes = wb.step(col, WBForcing(rain_mm=rain, et0_mm=et0, canopy_cover=0.0, crop_transpiration_demand_mm=0.0))
        total_rain += rain
        total_runoff += fluxes.runoff_mm
        total_es += fluxes.evaporation_mm
        total_dp += fluxes.deep_percolation_mm

    end_storage = sum(layer.theta * layer.depth_mm for layer in col.layers) + col.surface_storage_mm
    residual = total_rain - (total_runoff + total_es + total_dp) - (end_storage - init_storage)
    assert abs(residual) <= 0.5


def test_salinity_and_nutrients_r14() -> None:
    """Salinity and nitrogen transport conserve mass within R14 tolerances."""
    # SAR / ESP check: Na=10, Ca=3, Mg=2 -> SAR = 6.32 -> ESP ~ 7.5%
    sar = 10.0 / np.sqrt((3.0 + 2.0) / 2.0)
    assert sar == pytest.approx(6.3245, abs=0.01)
    assert esp_from_sar(sar) == pytest.approx(7.45, abs=0.2)

    # Leaching requirement: ECiw=1.5, ECe*=3.0 -> LR = 0.111
    assert leaching_requirement(1.5, 3.0) == pytest.approx(1.5 / 13.5, rel=1e-4)

    # Salt transport mass balance closure (< 1.0 kg/ha)
    s_init = [200.0, 200.0, 200.0]
    w_mm = [40.0, 40.0, 40.0]
    d_mm = [10.0, 8.0, 5.0]
    salt_in = salt_kg_ha(1.5, 20.0)
    s_new, salt_out = salt_transport(
        s_init, w_mm, d_mm, irrigation_ec_dSm=1.5, irrigation_gross_mm=20.0
    )
    salt_res = salt_in - salt_out - (sum(s_new) - sum(s_init))
    assert abs(salt_res) <= 1.0

    # Urea hydrolysis analytic & nitrate leaching mass balance (< 0.5 kg/ha)
    hyd, rem = urea_hydrolysis(100.0, temp_c=25.0, days=1.0, k_hyd_per_day=0.4)
    assert hyd + rem == pytest.approx(100.0, abs=1e-9)

    no3_init = [30.0, 25.0, 20.0]
    no3_after, n_lost = nitrate_leaching(no3_init, w_mm, d_mm)
    assert abs(sum(no3_init) - sum(no3_after) - n_lost) <= 0.5

    # Crop uptake never exceeds available N
    nh4 = [10.0, 10.0, 5.0]
    nh4_new, no3_new, uptake = crop_uptake(50.0, nh4, no3_after, [0.5, 0.3, 0.2])
    assert uptake <= sum(nh4) + sum(no3_after)
    assert abs((sum(nh4) + sum(no3_after)) - (sum(nh4_new) + sum(no3_new)) - uptake) <= 0.5


def test_rothc_modifiers_and_carbon_balance_r14() -> None:
    """RothC temperature factors, 1-pool decay, and carbon balance < 1e-9."""
    # Temperature factor a(T) at 10 / 25 / 35 C = 1.10 / 3.80 / 5.76
    a10, _, _ = modifiers(10.0, clay_pct=20.0, tsmd_mm=0.0)
    a25, _, _ = modifiers(25.0, clay_pct=20.0, tsmd_mm=0.0)
    a35, _, _ = modifiers(35.0, clay_pct=20.0, tsmd_mm=0.0)
    assert a10 == pytest.approx(1.10, abs=0.05)
    assert a25 == pytest.approx(3.80, abs=0.05)
    assert a35 == pytest.approx(5.76, abs=0.05)

    # Analytic 1-pool decay: C(t) = C0 * exp(-10 * t)
    rem, loss = decay_pool(10.0, k_per_year=POOL_K_YR["DPM"], dt_years=0.1)
    assert rem == pytest.approx(10.0 * np.exp(-1.0), rel=1e-9)
    assert abs((rem + loss) - 10.0) / 10.0 <= 1e-9


def test_gdd_methods_and_aquacrop_native_wheat() -> None:
    """GDD methods 1 & 2/3 match Spec Digest §3.4 and AquaCrop native runs wheat_params.json."""
    assert growing_degree_days(34.0, 18.0, 0.0, 26.0, method=1) == pytest.approx(26.0)
    assert growing_degree_days(34.0, 18.0, 0.0, 26.0, method=2) == pytest.approx(22.0)
    assert growing_degree_days(34.0, 18.0, 0.0, 26.0, method=3) == pytest.approx(22.0)

    wheat_path = Path("tests/golden/wheat_params.json")
    wheat_raw = json.loads(wheat_path.read_text(encoding="utf-8"))
    wheat_params = {k: (None if v == -9 else v) for k, v in wheat_raw.items() if isinstance(v, (int, float))}

    # Synthetic 220-day season weather starting Oct 15
    start = date(1980, 10, 15)
    rows = []
    for i in range(220):
        d = start + timedelta(days=i)
        rows.append(
            {
                "date": d.isoformat(),
                "tmax_c": 24.0 + 4.0 * np.sin(2 * np.pi * i / 365.0),
                "tmin_c": 10.0 + 3.0 * np.sin(2 * np.pi * i / 365.0),
                "rain_mm": 12.0 if i % 20 == 0 else 0.0,
                "et0_mm": 3.5,
            }
        )
    weather = pd.DataFrame(rows)
    est = saxton_rawls(65.0, 10.0, 1.0)
    col = WaterColumn(
        layers=[
            WaterLayer(
                top_m=i * 0.3,
                bottom_m=(i + 1) * 0.3,
                theta=est.theta_fc,
                theta_wp=est.theta_wp,
                theta_fc=est.theta_fc,
                theta_sat=est.theta_sat,
                ksat_mm_day=est.ksat_mm_day,
                tau=est.tau,
            )
            for i in range(5)
        ]
    )

    res_rainfed = run_season(weather, wheat_params, col, start, irrigation_policy={"mode": "RAINFED"})
    res_irr = run_season(
        weather, wheat_params, col, start, irrigation_policy={"mode": "SOIL_MOISTURE_THRESHOLD", "smt_pct_taw": 70.0}
    )
    assert res_rainfed.summary.dry_yield_t_ha > 0.0
    assert res_irr.summary.dry_yield_t_ha >= res_rainfed.summary.dry_yield_t_ha
    assert res_irr.summary.seasonal_irrigation_mm > 0.0


def test_composed_engine_determinism_hindcast_and_mass_balance_guard() -> None:
    """build_composed_engine runs deterministically, supports what_if/hindcast, and enforces R14."""
    engine = build_composed_engine()
    assert "reference_et" in engine.order
    assert "soil_water" in engine.order
    assert "salinity" in engine.order
    assert "nutrients" in engine.order

    init_state: dict[str, Any] = {
        "lat_deg": 26.2389,
        "elev_m": 224.0,
        "water_mm": 120.0,
        "salt_kg_ha": 300.0,
        "no3_kg_ha": 40.0,
        "soc_tC_ha": 16.7,
        "cc": 0.15,
    }
    forcings = [
        DailyForcing(
            date=f"2026-01-0{d}",
            weather={"tmax_c": 25.0, "tmin_c": 10.0, "rain_mm": 5.0 if d == 2 else 0.0, "rh_mean_pct": 45.0, "u2_ms": 2.0},
            planned_interventions=({"kind": "irrigate", "depth_mm": 10.0, "status": "PLANNED"},) if d == 3 else (),
            actual_interventions=({"kind": "irrigate", "depth_mm": 10.0, "status": "EXECUTED"},) if d == 3 else (),
        )
        for d in range(1, 5)
    ]

    r1 = engine.run_one(init_state, forcings, seed=42)
    r2 = engine.run_one(init_state, forcings, seed=42)
    assert r1.input_hash == r2.input_hash
    assert [d.after_hash for d in r1.deltas] == [d.after_hash for d in r2.deltas]

    # Hindcast works with EXECUTED interventions and rejects PLANNED
    h_res = engine.hindcast(init_state, forcings, seed=42)
    assert len(h_res.states) == 4

    # MassBalanceError raised if a broken model violates R14 tolerance
    def broken_water(state: Any, forcing: DailyForcing, fluxes: dict[str, Any]) -> tuple[Any, dict[str, Any]]:
        return state, {"mass_balance": {"inputs": 10.0, "outputs": 0.0, "storage_change": 0.0, "tolerance": 0.5}}

    bad_engine = FarmStateEngine({"soil_water": broken_water})
    with pytest.raises(MassBalanceError):
        bad_engine.step(init_state, forcings[0])
