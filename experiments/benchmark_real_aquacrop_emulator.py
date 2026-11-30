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
import math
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
FIT_SEASONS = (0, 1, 2, 3)
CALIBRATION_SEASON = 4
HELDOUT_SEASON = 5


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


def multiplier_predictive_summary(
    multiplier_draws: np.ndarray, *, baseline_yield_t_ha: float, n_predictions: int,
) -> dict[str, Any]:
    """Summarize calibrated multiplier bootstrap draws in yield units."""
    draws = np.asarray(multiplier_draws, dtype=float).ravel() * baseline_yield_t_ha
    if not len(draws) or not np.isfinite(draws).all() or n_predictions <= 0:
        raise ValueError("finite multiplier draws and a positive prediction count are required")
    return {
        "mean_t_ha": float(np.mean(draws)),
        "sd_t_ha": float(np.std(draws, ddof=1)) if len(draws) > 1 else 0.0,
        "lower90_t_ha": float(np.quantile(draws, 0.05)),
        "upper90_t_ha": float(np.quantile(draws, 0.95)),
        "n_predictions": n_predictions,
    }


def paired_skill_score_interval(
    observed: np.ndarray, baseline: np.ndarray, candidate: np.ndarray, *, seed: int, n_bootstrap: int = 2000,
) -> tuple[float, float]:
    """Paired scenario bootstrap CI for SS=1-RMSE(candidate)/RMSE(baseline)."""
    observed_arr = np.asarray(observed, float)
    baseline_arr, candidate_arr = np.asarray(baseline, float), np.asarray(candidate, float)
    if (baseline_arr.shape != candidate_arr.shape or baseline_arr.shape != observed_arr.shape
            or baseline_arr.ndim != 1 or len(baseline_arr) < 2):
        raise ValueError("observed, baseline, and candidate must have identical shape with at least two outcomes")
    if (n_bootstrap <= 0 or not np.isfinite(observed_arr).all() or not np.isfinite(baseline_arr).all()
            or not np.isfinite(candidate_arr).all()):
        raise ValueError("finite inputs and positive bootstrap count are required")
    rng = np.random.default_rng(seed)
    draws = np.empty(n_bootstrap)
    n = len(baseline_arr)
    for index in range(n_bootstrap):
        chosen = rng.integers(0, n, size=n)
        baseline_rmse = float(np.sqrt(np.mean(np.square(baseline_arr[chosen] - observed_arr[chosen]))))
        candidate_rmse = float(np.sqrt(np.mean(np.square(candidate_arr[chosen] - observed_arr[chosen]))))
        draws[index] = 1.0 - candidate_rmse / baseline_rmse if baseline_rmse > 0 else np.nan
    if not np.isfinite(draws).all():
        raise ValueError("bootstrap baseline RMSE must be positive in every resample")
    return float(np.quantile(draws, 0.025)), float(np.quantile(draws, 0.975))


def _ensemble_crps(samples: np.ndarray, observed: float) -> float:
    draws = np.asarray(samples, dtype=float).ravel()
    return float(np.mean(np.abs(draws - observed)) - 0.5 * np.mean(np.abs(draws[:, None] - draws[None, :])))


def _normal_crps(mean: float, sd: float, observed: float) -> float:
    sigma = max(sd, 1e-12)
    z = (observed - mean) / sigma
    phi = math.exp(-0.5 * z * z) / math.sqrt(2.0 * math.pi)
    cdf = 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))
    return float(sigma * (z * (2.0 * cdf - 1.0) + 2.0 * phi - 1.0 / math.sqrt(math.pi)))


def calibrated_multiplier_draws(
    y: np.ndarray, seasons: np.ndarray, *, fit_seasons: tuple[int, ...],
    generic_yields_by_season: dict[int, float], seed: int, n_bootstrap: int = 2000,
) -> np.ndarray:
    """Fit MLE f_hat on fit seasons and season/scenario-bootstrap its uncertainty.

    The simulator outcomes are exact MODEL_PREDICTED pseudo-observations, so no
    measurement sigma is invented. The existing Bayesian MultiplierBackend is
    left unchanged; this comparator is its zero-observation-noise MLE limit.
    """
    values, season_values = np.asarray(y, float), np.asarray(seasons)
    mask = np.isin(season_values, fit_seasons)
    if not mask.any() or n_bootstrap <= 0 or any(generic_yields_by_season.get(season, 0) <= 0 for season in fit_seasons):
        raise ValueError("positive generic baseline yields, fit outcomes, and positive bootstrap count required")
    fit_values = values[mask]
    if not np.isfinite(fit_values).all():
        raise ValueError("fit outcomes must be finite")
    fit_season_values = season_values[mask]
    blocks = [
        (fit_values[fit_season_values == season], np.full(np.sum(fit_season_values == season),
                                                           generic_yields_by_season[season]))
        for season in fit_seasons
    ]
    blocks = [block for block in blocks if len(block[0])]
    if not blocks:
        raise ValueError("no complete fit-season outcomes")
    rng = np.random.default_rng(seed)
    draws = np.empty(n_bootstrap)
    for index in range(n_bootstrap):
        selected_blocks = rng.integers(0, len(blocks), size=len(blocks))
        boot_pairs = []
        for block_idx in selected_blocks:
            values_block, baseline_block = blocks[block_idx]
            sampled = rng.integers(0, len(values_block), size=len(values_block))
            boot_pairs.append((values_block[sampled], baseline_block[sampled]))
        boot_values = np.concatenate([pair[0] for pair in boot_pairs])
        boot_baseline = np.concatenate([pair[1] for pair in boot_pairs])
        # Least-squares scale f_hat = argmin_f sum(y - f * y_generic)^2.
        draws[index] = float(np.dot(boot_values, boot_baseline) / np.dot(boot_baseline, boot_baseline))
    return draws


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

    baseline_crop = {**base_crop, "crop_id": "wheat"}
    baseline_start = perf_counter()
    generic_result = engine.run_season(
        weather, baseline_crop, soil, date(1979, 10, 15),
        irrigation_policy={"mode": "RAINFED", "curve_number": 46},
        simulation_start_date=date(1979, 10, 1), simulation_end_date=date(1985, 5, 30),
    )
    generic_baseline_seconds = perf_counter() - baseline_start
    generic_yields = {int(item["season"]): float(item["dry_yield_t_ha"]) for item in generic_result.seasons}

    X = np.asarray(rows)
    y = np.asarray(yields)
    seasons = np.asarray(season_ids)
    fitting = np.isin(seasons, (*FIT_SEASONS, CALIBRATION_SEASON))
    heldout = seasons == HELDOUT_SEASON
    emulator = FastTwinEmulator(alpha=0.10, n_estimators=40, seed=seed).fit_season_blocked(
        X[fitting], y[fitting], seasons[fitting], {CALIBRATION_SEASON},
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

    multiplier_bootstrap = calibrated_multiplier_draws(
        y, seasons, fit_seasons=FIT_SEASONS, generic_yields_by_season=generic_yields,
        seed=seed + 1, n_bootstrap=4000,
    )
    multiplier_summary = multiplier_predictive_summary(
        multiplier_bootstrap, baseline_yield_t_ha=generic_yields[HELDOUT_SEASON],
        n_predictions=len(y_holdout),
    )
    multiplier_mean = float(multiplier_summary["mean_t_ha"])
    multiplier_predictions = np.full(len(y_holdout), multiplier_mean)
    multiplier_draws_t_ha = multiplier_bootstrap * generic_yields[HELDOUT_SEASON]
    multiplier_crps = float(np.mean([_ensemble_crps(multiplier_draws_t_ha, value) for value in y_holdout]))
    multiplier_coverage = float(np.mean(
        (y_holdout >= multiplier_summary["lower90_t_ha"])
        & (y_holdout <= multiplier_summary["upper90_t_ha"])
    ))
    multiplier_rmse = float(np.sqrt(np.mean(np.square(multiplier_predictions - y_holdout))))
    candidate_prediction_sd = max((float(upper[0] - lower[0]) / (2.0 * 1.6448536269514722)), 1e-12)
    candidate_crps = float(np.mean([
        _normal_crps(float(mean), candidate_prediction_sd, float(observed))
        for mean, observed in zip(predicted, y_holdout, strict=True)
    ]))
    skill = float(1.0 - rmse / multiplier_rmse) if multiplier_rmse > 0 else None
    skill_ci = paired_skill_score_interval(
        y_holdout, multiplier_predictions, predicted, seed=seed + 2,
    )
    crps_gate = candidate_crps <= 0.95 * multiplier_crps
    rmse_gate = rmse <= 1.10 * multiplier_rmse
    coverage_gate = 0.80 <= coverage <= 0.97
    sample_gate = len(y) >= 300
    skill_gate = skill is not None and skill > 0
    simulator_sanity = bool(np.isfinite(y_holdout).all() and np.all(y_holdout >= 0.0))
    available_gate_pass = all((crps_gate, rmse_gate, coverage_gate, sample_gate, skill_gate, simulator_sanity))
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
        "split": {"fit_seasons": list(FIT_SEASONS), "calibration_seasons": [CALIBRATION_SEASON],
                  "heldout_season": HELDOUT_SEASON},
        "n_fit": int(np.sum(np.isin(seasons, FIT_SEASONS))),
        "n_calibration": int(np.sum(seasons == CALIBRATION_SEASON)), "n_heldout": int(np.sum(heldout)),
        "heldout_in_range": in_range, "heldout_coverage": coverage, "heldout_rmse_t_ha": rmse,
        "heldout_crps_t_ha": candidate_crps,
        "calibrated_multiplier_baseline": {
            "implementation": "least-squares f_hat = argmin_f sum((y - f * AquaCrop_generic)^2)",
            "generic_crop_yield_by_season_t_ha": generic_yields,
            "bootstrap": "paired scenario and fit-season block bootstrap; 4000 draws; seed=seed+1",
            "baseline_yield_t_ha_heldout": generic_yields[HELDOUT_SEASON],
            "multiplier_mean": float(np.mean(multiplier_bootstrap)),
            "multiplier_sd": float(np.std(multiplier_bootstrap, ddof=1)),
            "heldout_rmse_t_ha": multiplier_rmse,
            "heldout_crps_t_ha": multiplier_crps,
            "heldout_coverage90": multiplier_coverage,
            "heldout_interval_t_ha": [multiplier_summary["lower90_t_ha"], multiplier_summary["upper90_t_ha"]],
            "bootstrap_draws_t_ha": multiplier_draws_t_ha.tolist(),
        },
        "d1_comparison": {
            "comparison_baseline": "calibrated AquaCrop generic-to-fit-seasons multiplier",
            "skill_score": skill,
            "paired_scenario_bootstrap_95pct_skill_interval": list(skill_ci),
            "candidate_rmse_t_ha": rmse,
            "baseline_rmse_t_ha": multiplier_rmse,
            "candidate_crps_t_ha": candidate_crps,
            "baseline_crps_t_ha": multiplier_crps,
            "candidate_coverage90": coverage,
            "baseline_coverage90": multiplier_coverage,
            "gates": {
                "several_hundred_simulator_plot_seasons": {"pass": sample_gate, "measured": len(y), "minimum_used": 300},
                "positive_rmse_skill": {"pass": skill_gate, "measured": skill},
                "candidate_crps_at_least_5pct_better": {"pass": crps_gate},
                "candidate_rmse_not_over_10pct_worse": {"pass": rmse_gate},
                "candidate_interval_coverage_0_80_to_0_97": {"pass": coverage_gate},
                "simulator_output_physical_sanity": {"pass": simulator_sanity},
                "multi_season_heldout_validation": {"pass": False, "reason": "one held-out season measured"},
                "prior_parameter_stability": {"pass": False, "reason": "no prior promoted parameter set applies to this emulator fit"},
            },
            "available_metrics_pass": available_gate_pass,
            "promotion": "NOT PROMOTED: validation covers one held-out simulator season only and has no comparable prior promoted parameter set for the stability gate.",
            "uncertainty_limit": "paired bootstrap resamples the 50 held-out crop scenarios, not independent years; interval does not quantify season-to-season uncertainty",
        },
        "simulator_total_seconds": simulator_seconds,
        "simulator_seconds_per_plot_season": simulator_per_outcome,
        "emulator_seconds_for_heldout_batch": emulator_seconds,
        "emulator_seconds_per_plot_season": emulator_per_outcome,
        "measured_speedup": speedup,
        "simulator_seconds_note": "Includes adapter setup and six seasons per scenario; wall-clock, same host/run.",
        "emulator_seconds_note": "Prediction-only batch wall-clock; excludes training and calibration.",
        "fasttwin_version_hash": emulator.version_hash,
        "promotion": "NOT PROMOTED: one held-out season only; prior-parameter stability gate is not applicable/measurable for this emulator candidate.",
        "generic_baseline_simulator_seconds": generic_baseline_seconds,
        "field_validation": False, "simulator_runs": run_manifests,
    }
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    out_path = OUTPUT_DIR / f"d1_real_aquacrop_fasttwin_{n_scenarios}_{seed}.json"
    out_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--scenarios", type=int, default=32)
    parser.add_argument("--seed", type=int, default=181)
    args = parser.parse_args()
    print(json.dumps(run_benchmark(args.scenarios, args.seed), indent=2))
