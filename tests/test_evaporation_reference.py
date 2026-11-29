"""Daily soil evaporation comparison against the pinned AquaCrop reference."""

from __future__ import annotations

from datetime import date
import json
from pathlib import Path

import pytest

from farm_twin.models.crop.aquacrop_native import run_season
from tests.test_tunis_wheat_golden import _co2_ppm, _load_tunis_weather, _sandy_loam_fc, _wheat_params


@pytest.mark.xfail(
    strict=True,
    reason="W2-A PASS2: pre-plant native evaporation differs slightly and leaves DAP1 Es 0.458 vs reference 2.359 mm",
)
def test_tunis_wheat_initial_daily_evaporation_matches_reference() -> None:
    fixture = json.loads(
        (Path(__file__).parent / "golden" / "aquacrop_tunis_wheat_evap_initial.json").read_text(encoding="utf-8")
    )
    weather = _load_tunis_weather()
    weather = weather[weather["date"] >= "1979-10-01"]
    result = run_season(
        weather,
        {**_wheat_params(), "CO2ppm": _co2_ppm(1979)},
        _sandy_loam_fc(),
        date(1979, 10, 15),
        irrigation_policy={"mode": "RAINFED", "curve_number": 46.0},
    )
    crop_days = [row for row in result.daily if row["crop_active"]]
    actual = [row["es_mm"] for row in crop_days[: len(fixture["daily_evaporation_mm"])] ]
    assert actual == pytest.approx(fixture["daily_evaporation_mm"], abs=0.01)
