"""Measure FastTwin against real AquaCrop-OSPy 3.1.2 Tunis wheat runs.

This is a small simulator-trained benchmark, not evidence for promotion under D1.
The last complete season is held out; an earlier complete season calibrates
conformal intervals. No field data or field-validation claim is involved.
"""
from __future__ import annotations

import argparse
from datetime import date
import hashlib
import importlib.metadata
import json
from pathlib import Path
import subprocess
from time import perf_counter
from typing import Any

import numpy as np
import pandas as pd

from farm_twin.emulator.fast_twin import FastTwinEmulator, latin_hypercube_sample
from farm_twin.models.crop.engine import AquaCropOSPyEngine
from farm_twin.models.soil.water_balance import WaterColumn, WaterLayer

ROOT = Path(__file__).resolve().parents[1]
GOLDEN = ROOT / "tests" / "golden"
OUTPUT_DIR = ROOT / "docs" / "benchmarks"
BOUNDS = [(0.90, 0.99), (12.0, 18.0), (0.005, 0.010)]
FEATURES = ["CCx", "WP", "CGC", "season_rain_mm", "season_et0_mm", "season_mean_temp_c"]


def build_scenario_design(n: int, seed: int = 181) -> np.ndarray:
    return latin_hypercube_sample(n, BOUNDS, seed)


def season_features(weather: pd.DataFrame, dates: list[str]) -> tuple[float, float, float]:
    """Summarize known daily forcing over one realized crop season."""
    selected = weather.loc[pd.to_datetime(weather["date"]).dt.strftime("%Y-%m-%d").isin(dates)]
    if selected.empty:
        raise ValueError("season has no matching daily weather forcing")
    rain = float(selected["rain_mm"].sum())
    et0 = float(selected["et0_mm"].sum())
    mean_temp = float(((selected["tmin_c"] + selected["tmax_c"]) / 2.0).mean())
    return rain, et0, mean_temp


def _inputs() -> tuple[pd.DataFrame, dict[str, Any], WaterColumn]:
    weather = pd.read_csv(GOLDEN / "tunis_climate.csv").rename(columns={
        "Date": "date", "MinTemp": "tmin_c", "MaxTemp": "tmax_c",
        "Precipitation": "rain_mm", "ReferenceET": "et0_mm",
    })
    weather["date"] = pd.to_datetime(weather["date"])
    raw = json.loads((GOLDEN / "wheat_params.json").read_text(encoding="utf-8"))
    crop = {k: v for k, v in raw.items() if isinstance(v, (int, float)) and v != -9}
    soil = WaterColumn(rew_mm=7, layers=[
        WaterLayer(top_m=i * 0.2, bottom_m=(i + 1) * 0.2, theta=0.22,
                   theta_dry=0.05, theta_wp=0.10, theta_fc=0.22,
                   theta_sat=0.41, ksat_mm_day=1200, tau=0.78)
        for i in range(10)
    ])
    return weather, crop, soil


def run_benchmark(n_scenarios: int = 32, seed: int = 181) -> dict[str, Any]:
    if n_scenarios < 10:
        raise ValueError("at least 10 scenarios are required for a season-blocked report")
    weather, base_crop, soil = _inputs()
    design = build_scenario_design(n_scenarios, seed)
    engine = AquaCropOSPyEngine()
    rows: list[list[float]] = []
    yields: list[float] = []
    season_ids: list[int] = []
    simulator_seconds = 0.0
    run_manifests: list[dict[str, Any]] = []
    for scenario_idx, (ccx, wp, cgc) in enumerate(design):
        crop = {**base_crop, "crop_id": "wheat", "CCx": float(ccx), "WP": float(wp), "CGC": float(cgc)}
        start = perf_counter()
        result = engine.run_season(
            weather, crop, soil, date(1979, 10, 15),
            irrigation_policy={"mode": "RAINFED", "curve_number": 46},
            simulation_start_date=date(1979, 10, 1), simulation_end_date=date(1985, 5, 30),
        )
        elapsed = perf_counter() - start
        simulator_seconds += elapsed
        daily = pd.DataFrame(result.daily)
        for season in result.seasons:
            season_idx = int(season["season"])
            season_dates = daily.loc[daily["season"] == season_idx, "date"].tolist()
            rain, et0, temp = season_features(weather, season_dates)
            rows.append([float(ccx), float(wp), float(cgc), rain, et0, temp])
            yields.append(float(season["dry_yield_t_ha"]))
            season_ids.append(season_idx)
        run_manifests.append({
            "scenario": scenario_idx, "elapsed_seconds": elapsed,
            "data_hash": result.provenance["data_hash"],
            "simulator_hash": result.provenance["simulator_hash"],
            "code_commit": result.provenance["code_commit"],
        })

    X = np.asarray(rows)
    y = np.asarray(yields)
    seasons = np.asarray(season_ids)
    train_calibration = np.isin(seasons, [0, 1, 2, 3, 4])
    heldout = seasons == 5
    # Season 4 is the sole conformal calibration block; seasons 0-3 fit.
    fitting = train_calibration
    emulator = FastTwinEmulator(alpha=0.10, n_estimators=40, seed=seed).fit_season_blocked(
        X[fitting], y[fitting], seasons[fitting], {4},
    )
    X_holdout, y_holdout = X[heldout], y[heldout]
    if len(y_holdout) == 0:
        raise RuntimeError("the final simulator season was absent from benchmark output")
    in_range = emulator.in_range(X_holdout)
    prediction_start = perf_counter()
    predicted, (lower, upper) = emulator.predict(X_holdout)
    emulator_seconds = perf_counter() - prediction_start
    coverage = float(np.mean((y_holdout >= lower) & (y_holdout <= upper)))
    rmse = float(np.sqrt(np.mean(np.square(predicted - y_holdout))))
    simulator_per_outcome = simulator_seconds / len(y)
    emulator_per_outcome = emulator_seconds / len(y_holdout)
    speedup = simulator_per_outcome / emulator_per_outcome if emulator_per_outcome else None
    simulator_hash = run_manifests[0]["simulator_hash"]
    weather_hash = hashlib.sha256((GOLDEN / "tunis_climate.csv").read_bytes()).hexdigest()
    try:
        commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, check=True,
                                text=True, timeout=2).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        commit = None
    report = {
        "benchmark": "real_aquacrop_fasttwin_season_blocked",
        "created_utc": pd.Timestamp.now(tz="UTC").isoformat(),
        "n_scenarios": n_scenarios, "n_plot_seasons": len(y), "seed": seed,
        "simulator": "AquaCrop-OSPy", "simulator_version": importlib.metadata.version("aquacrop"),
        "simulator_hash": simulator_hash, "code_commit": commit,
        "data_hash": weather_hash, "prior_hash": None,
        "prior_hash_note": "NOT APPLICABLE: this is a deterministic simulator benchmark; no posterior prior was used",
        "features": FEATURES, "target": "dry_yield_t_ha",
        "split": {"fit_seasons": [0, 1, 2, 3], "calibration_seasons": [4], "heldout_season": 5},
        "n_fit": int(np.sum(np.isin(seasons, [0, 1, 2, 3]))),
        "n_calibration": int(np.sum(seasons == 4)), "n_heldout": int(np.sum(heldout)),
        "heldout_in_range": in_range, "heldout_coverage": coverage, "heldout_rmse_t_ha": rmse,
        "simulator_total_seconds": simulator_seconds,
        "simulator_seconds_per_plot_season": simulator_per_outcome,
        "emulator_seconds_for_heldout_batch": emulator_seconds,
        "emulator_seconds_per_plot_season": emulator_per_outcome,
        "measured_speedup": speedup,
        "simulator_seconds_note": "Includes adapter setup and six seasons per scenario; wall-clock, same host/run.",
        "emulator_seconds_note": "Prediction-only batch wall-clock; excludes training and calibration.",
        "fasttwin_version_hash": emulator.version_hash,
        "promotion": "NOT PROMOTED: this benchmark has fewer than several hundred plot-seasons and does not compare the calibrated multiplier baseline required by D1.",
        "field_validation": False, "simulator_runs": run_manifests,
    }
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    out_path = OUTPUT_DIR / f"real_aquacrop_fasttwin_{n_scenarios}_{seed}.json"
    out_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--scenarios", type=int, default=32)
    parser.add_argument("--seed", type=int, default=181)
    args = parser.parse_args()
    print(json.dumps(run_benchmark(args.scenarios, args.seed), indent=2))
