from datetime import date
import json
from pathlib import Path

import pandas as pd

from farm_twin.models.crop.aquacrop_native import run_season
from farm_twin.models.soil.water_balance import WaterColumn, WaterLayer


def test_native_engine_result_always_exposes_reference_mismatch_warning() -> None:
    fixture = Path(__file__).parent / "golden"
    weather = pd.read_csv(fixture / "tunis_climate.csv").rename(
        columns={"Date": "date", "MinTemp": "tmin_c", "MaxTemp": "tmax_c",
                 "Precipitation": "rain_mm", "ReferenceET": "et0_mm"}
    )
    params = json.loads((fixture / "wheat_params.json").read_text(encoding="utf-8"))
    params = {key: value for key, value in params.items() if isinstance(value, (int, float)) and value != -9}
    soil = WaterColumn(rew_mm=7, layers=[WaterLayer(
        top_m=i * .2, bottom_m=(i + 1) * .2, theta=.22, theta_dry=.05, theta_wp=.10,
        theta_fc=.22, theta_sat=.41, ksat_mm_day=1200, tau=.78) for i in range(10)])
    result = run_season(weather, params, soil, date(1979, 10, 15))
    assert result.summary.engine_id == "aquacrop_native"
    assert "native engine not reference-matched" in result.summary.must_show
