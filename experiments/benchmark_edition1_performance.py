"""Measure the pinned reference crop engine on its bundled wheat season fixture.

This is a runtime benchmark only. Repeated calls reuse the same immutable season
inputs, so they are not independent simulation evidence or scientific samples.
"""

from __future__ import annotations

import argparse
from datetime import date
import hashlib
import importlib.metadata
import json
import platform
from pathlib import Path
import subprocess
import sys
import time
from typing import Any

import pandas as pd

from farm_twin.models.crop.engine import AquaCropOSPyEngine
from farm_twin.models.soil.water_balance import WaterColumn, WaterLayer

ROOT = Path(__file__).resolve().parents[1]
GOLDEN = ROOT / "tests" / "golden"


def run_reference_benchmark(repeats: int = 100) -> dict[str, Any]:
    if repeats < 1:
        raise ValueError("repeats must be positive")
    weather_path = GOLDEN / "tunis_climate.csv"
    crop_path = GOLDEN / "wheat_params.json"
    weather = pd.read_csv(weather_path).rename(
        columns={
            "Date": "date",
            "MinTemp": "tmin_c",
            "MaxTemp": "tmax_c",
            "Precipitation": "rain_mm",
            "ReferenceET": "et0_mm",
        }
    )
    days = pd.to_datetime(weather["date"])
    weather = weather[(days >= "1979-10-01") & (days <= "1980-05-30")].reset_index(drop=True)
    crop_raw = json.loads(crop_path.read_text(encoding="utf-8"))
    crop = {key: value for key, value in crop_raw.items() if isinstance(value, (int, float)) and value != -9}
    crop["crop_id"] = "wheat"
    initial_water = WaterColumn(
        rew_mm=7,
        layers=[
            WaterLayer(
                top_m=i * 0.2,
                bottom_m=(i + 1) * 0.2,
                theta=0.22,
                theta_dry=0.05,
                theta_wp=0.10,
                theta_fc=0.22,
                theta_sat=0.41,
                ksat_mm_day=1200,
                tau=0.78,
            )
            for i in range(10)
        ],
    )
    engine = AquaCropOSPyEngine()
    kwargs = {
        "irrigation_policy": {"mode": "RAINFED", "curve_number": 46},
        "simulation_start_date": date(1979, 10, 1),
        "simulation_end_date": date(1980, 5, 30),
    }
    engine.run_season(weather, crop, initial_water, date(1979, 10, 15), **kwargs)
    started = time.perf_counter()
    for _ in range(repeats):
        engine.run_season(weather, crop, initial_water, date(1979, 10, 15), **kwargs)
    elapsed = time.perf_counter() - started
    commit = subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True
    ).stdout.strip()
    return {
        "workload": f"{repeats} repeated reference-engine calls for bundled 1979-1980 wheat season",
        "simulator": "AquaCrop-OSPy",
        "simulator_version": importlib.metadata.version("aquacrop"),
        "repeats": repeats,
        "season_days": len(weather),
        "total_seconds": elapsed,
        "seconds_per_scenario": elapsed / repeats,
        "scenarios_per_second": repeats / elapsed,
        "warmup_runs_excluded": 1,
        "inputs_are_identical_repeated_workload": True,
        "weather_sha256": hashlib.sha256(weather_path.read_bytes()).hexdigest(),
        "crop_params_sha256": hashlib.sha256(crop_path.read_bytes()).hexdigest(),
        "code_commit": commit,
        "python": sys.version.split()[0],
        "platform": platform.platform(),
        "emulator_used": False,
        "10yr_50x5": "NOT RUN: no bundled 10-year daily weather fixture and no whole-property batch runner; do not synthesize missing forcing.",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repeats", type=int, default=100)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = run_reference_benchmark(args.repeats)
    rendered = json.dumps(result, indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
