"""Real AquaCrop-OSPy adapter regression tests against the pinned Tunis fixture."""
from datetime import date
import json
from pathlib import Path

import pandas as pd
import pytest

from farm_twin.models.crop.engine import AquaCropOSPyEngine, get_primary_crop_engine
from farm_twin.models.soil.water_balance import WaterColumn, WaterLayer

GOLDEN = Path(__file__).parent / "golden"


def _inputs():
    raw_weather = pd.read_csv(GOLDEN / "tunis_climate.csv")
    weather = raw_weather.rename(columns={
        "Date": "date", "MinTemp": "tmin_c", "MaxTemp": "tmax_c",
        "Precipitation": "rain_mm", "ReferenceET": "et0_mm",
    })
    raw = json.loads((GOLDEN / "wheat_params.json").read_text(encoding="utf-8"))
    crop = {key: value for key, value in raw.items() if isinstance(value, (int, float)) and value != -9}
    soil = WaterColumn(rew_mm=7, layers=[
        WaterLayer(top_m=i * 0.2, bottom_m=(i + 1) * 0.2, theta=0.22,
                   theta_dry=0.05, theta_wp=0.10, theta_fc=0.22,
                   theta_sat=0.41, ksat_mm_day=1200, tau=0.78)
        for i in range(10)
    ])
    return weather, crop, soil


def test_reference_engine_matches_all_six_tunis_rainfed_yields_and_daily_cc():
    weather, crop, soil = _inputs()
    golden = json.loads((GOLDEN / "aquacrop_tunis_wheat_full.json").read_text(encoding="utf-8"))
    crop["crop_id"] = "wheat"
    result = AquaCropOSPyEngine().run_season(
        weather, crop, soil, date(1979, 10, 15), irrigation_policy={"mode": "RAINFED", "curve_number": 46},
        simulation_start_date=date(1979, 10, 1), simulation_end_date=date(1985, 5, 30),
    )
    assert result.engine_id == "aquacrop_ospy"
    assert result.simulator_version == "3.1.2"
    assert [season["dry_yield_t_ha"] for season in result.seasons] == pytest.approx(
        golden["rainfed_dry_yield_t_ha"], rel=0.03,
    )
    assert [row["cc"] for row in result.daily] == pytest.approx(golden["rainfed_daily_cc"], abs=0.01)
    expected_et0 = dict(zip(pd.to_datetime(weather["date"]).dt.date, weather["et0_mm"], strict=True))
    assert all(row["et0_mm"] == pytest.approx(expected_et0[date.fromisoformat(row["date"])]) for row in result.daily)
    assert all(row["biomass_t_ha"] >= 0 and row["hi"] >= 0 and row["irrigation_mm"] >= 0 for row in result.daily)
    assert result.must_show == ["AquaCrop-OSPy reference-matched; not field-validated"]
    assert result.daily[0]["provenance"]["source"] == "MODEL_PREDICTED"
    assert result.provenance["simulator_hash"]
    assert result.provenance["data_hash"]


def test_reference_engine_matches_all_six_tunis_smt70_irrigation_totals():
    weather, crop, soil = _inputs()
    golden = json.loads((GOLDEN / "aquacrop_tunis_wheat_full.json").read_text(encoding="utf-8"))
    result = AquaCropOSPyEngine().run_season(
        weather, crop, soil, date(1979, 10, 15),
        irrigation_policy={"mode": "SOIL_MOISTURE_THRESHOLD", "smt_pct_taw": 70, "curve_number": 46},
        simulation_start_date=date(1979, 10, 1), simulation_end_date=date(1985, 5, 30),
    )
    assert [season["seasonal_irrigation_mm"] for season in result.seasons] == pytest.approx(
        golden["smt70_seasonal_irrigation_mm"], abs=5,
    )


def test_primary_crop_engine_factory_selects_pinned_reference():
    assert isinstance(get_primary_crop_engine(), AquaCropOSPyEngine)
