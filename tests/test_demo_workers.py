"""Real scientific worker handlers operate only on supplied forcings and payoffs."""
from datetime import date
import json
from pathlib import Path

import pandas as pd
import pytest

from farm_twin.api.demo_workers import run_optimization_job, run_simulation_job


def test_optimization_job_uses_supplied_payoff_and_returns_selected_option() -> None:
    result = run_optimization_job({
        "payoff": [[[5, 6], [3, 10]]], "capex": [[1, 2]], "budget": 2,
        "alpha": 0.5, "risk_lambda": 0,
    })
    assert result["status"] == "optimal"
    assert result["option_indices"] == [1]
    assert result["expected_npv"] == pytest.approx(6.5)


def test_simulation_job_defaults_to_reference_engine_on_supplied_weather() -> None:
    root = Path(__file__).parent / "golden"
    weather = pd.read_csv(root / "tunis_climate.csv").rename(columns={
        "Date": "date", "MinTemp": "tmin_c", "MaxTemp": "tmax_c",
        "Precipitation": "rain_mm", "ReferenceET": "et0_mm",
    }).to_dict(orient="records")
    params = json.loads((root / "wheat_params.json").read_text(encoding="utf-8"))
    params = {key: value for key, value in params.items() if isinstance(value, (int, float)) and value != -9}
    layers = [{"top_m": i * .2, "bottom_m": (i + 1) * .2, "theta": .22, "theta_dry": .05,
               "theta_wp": .10, "theta_fc": .22, "theta_sat": .41, "ksat_mm_day": 1200, "tau": .78}
              for i in range(10)]
    result = run_simulation_job({
        "weather": weather, "crop_parameters": params, "soil": {"rew_mm": 7, "layers": layers},
        "planting_date": date(1979, 10, 15).isoformat(), "irrigation_policy": {"mode": "RAINFED"},
    })
    assert result["engine_id"] == "aquacrop_ospy"
    assert result["must_show"] == ["AquaCrop-OSPy reference-matched; not field-validated"]
    assert result["daily_rows"] > 100


def test_native_experimental_engine_requires_gate_before_running(monkeypatch) -> None:
    monkeypatch.delenv("FARM_TWIN_ALLOW_EXPERIMENTAL_NATIVE_ENGINE", raising=False)
    with pytest.raises(ValueError, match="experimental gate"):
        run_simulation_job({
            "engine_id": "aquacrop_native", "weather": [], "crop_parameters": {},
            "soil": {"rew_mm": 1, "layers": [{
                "top_m": 0, "bottom_m": 1, "theta": 0.2, "theta_dry": 0.05,
                "theta_wp": 0.1, "theta_fc": 0.2, "theta_sat": 0.4,
                "ksat_mm_day": 10, "tau": 0.5,
            }]}, "planting_date": "2020-01-01",
        })
