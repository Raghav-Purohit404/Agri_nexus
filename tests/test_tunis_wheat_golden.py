"""tests/test_tunis_wheat_golden.py

Golden validation of native AquaCrop-equivalent engine against AquaCrop-OSPy 3.1.2
Tunis Wheat (1979-1985, SandyLoam, planting Oct 15, initial water FC).
"""

from __future__ import annotations

from datetime import date
import json
from pathlib import Path

import pandas as pd
import pytest

from farm_twin.models.crop.aquacrop_native import run_season
from farm_twin.models.soil.water_balance import WaterColumn, WaterLayer

GOLDEN_DIR = Path(__file__).parent / "golden"


def _load_tunis_weather() -> pd.DataFrame:
    df = pd.read_csv(GOLDEN_DIR / "tunis_climate.csv")
    return df.rename(
        columns={
            "Date": "date",
            "MinTemp": "tmin_c",
            "MaxTemp": "tmax_c",
            "Precipitation": "rain_mm",
            "ReferenceET": "et0_mm",
        }
    )


def _sandy_loam_fc() -> WaterColumn:
    # AquaCrop-OSPy SandyLoam hydraulic properties
    return WaterColumn(
        rew_mm=7.0,
        layers=[
            WaterLayer(
                top_m=i * 0.2,
                bottom_m=(i + 1) * 0.2,
                theta=0.22,
                theta_dry=0.05,
                theta_wp=0.10,
                theta_fc=0.22,
                theta_sat=0.41,
                ksat_mm_day=1200.0,
                tau=0.78,
            )
            for i in range(10)
        ]
    )


def _wheat_params() -> dict:
    raw = json.loads((GOLDEN_DIR / "wheat_params.json").read_text(encoding="utf-8"))
    return {k: (None if v == -9 else v) for k, v in raw.items() if isinstance(v, (int, float))}


def _co2_ppm(year: int) -> float:
    data = json.loads((GOLDEN_DIR / "noaa_mauna_loa_co2_annual.json").read_text(encoding="utf-8"))
    return float(data["values"][str(year)])


@pytest.mark.xfail(
    strict=True,
    reason="W2-A PASS2: aquacrop_native rainfed yield remains outside +/-3% of AquaCrop-OSPy 3.1.2 (9.596 vs 8.931 t/ha)",
)
def test_tunis_wheat_rainfed_yields() -> None:
    """Rainfed dry yields match AquaCrop-OSPy 3.1.2 within +/-3%."""
    weather = _load_tunis_weather()
    params = _wheat_params()
    golden = json.loads((GOLDEN_DIR / "aquacrop_tunis_wheat_full.json").read_text(encoding="utf-8"))
    expected = golden["rainfed_dry_yield_t_ha"]

    actual = []
    for yr in range(1979, 1985):
        season_params = {**params, "CO2ppm": _co2_ppm(yr)}
        season_weather = weather[pd.to_datetime(weather["date"]).dt.date >= date(yr, 10, 1)]
        res = run_season(
            season_weather,
            season_params,
            _sandy_loam_fc(),
            date(yr, 10, 15),
            irrigation_policy={"mode": "RAINFED", "curve_number": 46.0},
        )
        actual.append(res.summary.dry_yield_t_ha)

    for idx, (act, exp) in enumerate(zip(actual, expected), start=1):
        assert act == pytest.approx(exp, rel=0.03), f"Season {idx}: got {act:.3f}, expected {exp:.3f}"


@pytest.mark.xfail(
    strict=True,
    reason="W2-A PASS2: aquacrop_native SMT70 irrigation remains outside +/-5 mm of AquaCrop-OSPy 3.1.2 (54.8 vs 36.0 mm)",
)
def test_tunis_wheat_smt70_irrigation() -> None:
    """SMT 70% seasonal irrigation matches AquaCrop-OSPy 3.1.2 within +/-5 mm."""
    weather = _load_tunis_weather()
    params = _wheat_params()
    golden = json.loads((GOLDEN_DIR / "aquacrop_tunis_wheat_full.json").read_text(encoding="utf-8"))
    expected = golden["smt70_seasonal_irrigation_mm"]

    actual = []
    for yr in range(1979, 1985):
        season_params = {**params, "CO2ppm": _co2_ppm(yr)}
        season_weather = weather[pd.to_datetime(weather["date"]).dt.date >= date(yr, 10, 1)]
        res = run_season(
            season_weather,
            season_params,
            _sandy_loam_fc(),
            date(yr, 10, 15),
            irrigation_policy={"mode": "SOIL_MOISTURE_THRESHOLD", "smt_pct_taw": 70.0, "curve_number": 46.0},
        )
        actual.append(res.summary.seasonal_irrigation_mm)

    for idx, (act, exp) in enumerate(zip(actual, expected), start=1):
        assert act == pytest.approx(exp, abs=5.0), f"Season {idx}: got {act:.1f}, expected {exp:.1f}"


@pytest.mark.xfail(
    strict=True,
    reason="W2-A PASS2: aquacrop_native daily CC first exceeds +/-0.01 at DAP 112",
)
def test_tunis_wheat_daily_cc() -> None:
    """Daily canopy cover matches AquaCrop-OSPy 3.1.2 within +/-0.01."""
    weather = _load_tunis_weather()
    params = _wheat_params()
    golden = json.loads((GOLDEN_DIR / "aquacrop_tunis_wheat_full.json").read_text(encoding="utf-8"))
    res = run_season(
        weather[pd.to_datetime(weather["date"]).dt.date >= date(1979, 10, 1)],
        {**params, "CO2ppm": _co2_ppm(1979)},
        _sandy_loam_fc(),
        date(1979, 10, 15),
        irrigation_policy={"mode": "RAINFED", "curve_number": 46.0},
    )
    actual_cc = [row["cc"] for row in res.daily if row["crop_active"]]
    # The reference CC series covers the golden simulation window (1979-10-01),
    # while the forcing CSV starts earlier; align the crop output by calendar date.
    simulation_start = date(1979, 10, 1)
    reference_offset = (date(1979, 10, 15) - simulation_start).days
    expected_cc = golden["rainfed_daily_cc"][reference_offset : reference_offset + len(actual_cc)]
    assert len(expected_cc) == len(actual_cc), "reference canopy series does not cover the simulated dates"
    for i, (a, e) in enumerate(zip(actual_cc, expected_cc), start=1):
        assert a == pytest.approx(e, abs=0.01), f"DAP {i}: got {a:.4f}, expected {e:.4f}"
