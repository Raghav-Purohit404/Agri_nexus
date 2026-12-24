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
from farm_twin.calibration.promotion_gate import BASELINE_LADDER, evaluate_candidate
from farm_twin.models.crop.engine import AquaCropOSPyEngine
from farm_twin.models.soil.water_balance import WaterColumn, WaterLayer

ROOT = Path(__file__).resolve().parents[1]
GOLDEN = ROOT / "tests" / "golden"
OUTPUT_DIR = ROOT / "docs" / "benchmarks"
BOUNDS = [(0.90, 0.99), (12.0, 18.0), (0.005, 0.010)]
FEATURES = ["CCx", "WP", "CGC", "season_rain_mm", "season_et0_mm", "season_mean_temp_c"]
MIN_FIT_YEARS = 3
MIN_HELDOUT_YEARS = 10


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


def forward_year_block_folds(years: list[int], *, min_train_years: int = 3) -> list[dict[str, Any]]:
    """Create forward-only fit/calibration/holdout folds on whole crop years."""
    ordered = sorted(set(int(year) for year in years))
    if min_train_years < 1 or len(ordered) < min_train_years + 2:
        raise ValueError("need min_train_years plus calibration and held-out year blocks")
    if len(ordered) != len(years):
        raise ValueError("year blocks must be unique")
    if any(right - left != 1 for left, right in zip(ordered, ordered[1:])):
        raise ValueError("year blocks must be contiguous")
    folds = []
    for heldout_idx in range(min_train_years + 1, len(ordered)):
        folds.append({
            "fit_years": ordered[: heldout_idx - 1],
            "calibration_year": ordered[heldout_idx - 1],
            "heldout_year": ordered[heldout_idx],
        })
    return folds


def year_blocked_skill_interval(
    observed: np.ndarray,
    baseline: np.ndarray,
    candidate: np.ndarray,
    years: np.ndarray,
    *,
    seed: int,
    n_bootstrap: int = 4000,
) -> tuple[float, float]:
    """Paired bootstrap CI resampling complete held-out calendar-year blocks."""
    y = np.asarray(observed, dtype=float)
    base, pred = np.asarray(baseline, dtype=float), np.asarray(candidate, dtype=float)
    year_ids = np.asarray(years)
    if y.ndim != 1 or base.shape != y.shape or pred.shape != y.shape or year_ids.shape != y.shape:
        raise ValueError("observed, baseline, candidate and years must have identical 1-D shapes")
    if not np.isfinite(y).all() or not np.isfinite(base).all() or not np.isfinite(pred).all():
        raise ValueError("year-blocked bootstrap inputs must be finite")
    blocks = [np.flatnonzero(year_ids == year) for year in np.unique(year_ids)]
    if len(blocks) < 2:
        raise ValueError("at least two year blocks are required")
    if n_bootstrap <= 0:
        raise ValueError("n_bootstrap must be positive")
    rng = np.random.default_rng(seed)
    draws = np.empty(n_bootstrap, dtype=float)
    for draw_idx in range(n_bootstrap):
        chosen_years = rng.integers(0, len(blocks), size=len(blocks))
        indices = np.concatenate([blocks[int(idx)] for idx in chosen_years])
        base_rmse = float(np.sqrt(np.mean(np.square(base[indices] - y[indices]))))
        candidate_rmse = float(np.sqrt(np.mean(np.square(pred[indices] - y[indices]))))
        if base_rmse <= 0:
            raise ValueError("baseline RMSE must be positive in every year-block resample")
        draws[draw_idx] = 1.0 - candidate_rmse / base_rmse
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


def run_benchmark(n_scenarios: int = 50, seed: int = 181) -> dict[str, Any]:
    if n_scenarios < 10:
        raise ValueError("at least 10 scenarios are required for a season-blocked report")
    weather, base_crop, soil = _inputs()
    weather_first_date = weather["date"].iloc[0].date()
    last_date = weather["date"].iloc[-1].date()
    crop_start_candidates = [
        value.date() for value in weather["date"]
        if value.month == 10 and value.day == 1
    ]
    if not crop_start_candidates or last_date < date(last_date.year, 5, 30):
        raise ValueError("bundled daily weather does not cover full wheat season boundaries")
    simulation_start = crop_start_candidates[0]
    planting_date = date(simulation_start.year, 10, 15)
    design = build_scenario_design(n_scenarios, seed)
    engine = AquaCropOSPyEngine()
    rows: list[list[float]] = []
    yields: list[float] = []
    season_years: list[int] = []
    simulator_seconds = 0.0
    run_manifests: list[dict[str, Any]] = []
    for scenario_idx, (ccx, wp, cgc) in enumerate(design):
        crop = {**base_crop, "crop_id": "wheat", "CCx": float(ccx), "WP": float(wp), "CGC": float(cgc)}
        start = perf_counter()
        result = engine.run_season(
            weather, crop, soil, planting_date,
            irrigation_policy={"mode": "RAINFED", "curve_number": 46},
            simulation_start_date=simulation_start, simulation_end_date=last_date,
        )
        elapsed = perf_counter() - start
        simulator_seconds += elapsed
        daily = pd.DataFrame(result.daily)
        for season in result.seasons:
            season_idx = int(season["season"])
            year = int(str(season["harvest_date"]).replace("/", "-")[:4])
            season_dates = daily.loc[daily["season"] == season_idx, "date"].tolist()
            rain, et0, temp = season_features(weather, season_dates)
            rows.append([float(ccx), float(wp), float(cgc), rain, et0, temp])
            yields.append(float(season["dry_yield_t_ha"]))
            season_years.append(year)
        run_manifests.append({
            "scenario": scenario_idx, "elapsed_seconds": elapsed,
            "data_hash": result.provenance["data_hash"],
            "simulator_hash": result.provenance["simulator_hash"],
            "code_commit": result.provenance["code_commit"],
            "season_years": [int(str(item["harvest_date"]).replace("/", "-")[:4]) for item in result.seasons],
        })

    baseline_crop = {**base_crop, "crop_id": "wheat"}
    baseline_start = perf_counter()
    generic_result = engine.run_season(
        weather, baseline_crop, soil, planting_date,
        irrigation_policy={"mode": "RAINFED", "curve_number": 46},
        simulation_start_date=simulation_start, simulation_end_date=last_date,
    )
    generic_baseline_seconds = perf_counter() - baseline_start
    generic_yields = {
        int(str(item["harvest_date"]).replace("/", "-")[:4]): float(item["dry_yield_t_ha"])
        for item in generic_result.seasons
    }

    X = np.asarray(rows)
    y = np.asarray(yields)
    years = np.asarray(season_years, dtype=int)
    unique_years = sorted(set(season_years))
    if len(unique_years) < MIN_HELDOUT_YEARS + MIN_FIT_YEARS + 1:
        raise ValueError(
            f"need at least {MIN_HELDOUT_YEARS} forward held-out years after fit/calibration; found {len(unique_years)}"
        )
    folds = forward_year_block_folds(unique_years, min_train_years=MIN_FIT_YEARS)
    fold_metrics: list[dict[str, Any]] = []
    heldout_year_rows: list[int] = []
    heldout_y: list[float] = []
    baseline_predictions: list[float] = []
    candidate_predictions: list[float] = []
    candidate_crps_values: list[float] = []
    baseline_crps_values: list[float] = []
    candidate_coverage: list[bool] = []
    heldout_in_range: list[bool] = []
    excluded_years: list[int] = []
    emulator_prediction_seconds = 0.0

    for fold_idx, fold in enumerate(folds):
        fit_years = tuple(fold["fit_years"])
        calibration_year = int(fold["calibration_year"])
        heldout_year = int(fold["heldout_year"])
        fit_mask = np.isin(years, fit_years)
        calibration_mask = years == calibration_year
        test_mask = years == heldout_year
        emulator = FastTwinEmulator(alpha=0.10, n_estimators=40, seed=seed + fold_idx).fit_season_blocked(
            X[fit_mask | calibration_mask], y[fit_mask | calibration_mask],
            years[fit_mask | calibration_mask], {calibration_year},
        )
        y_cal = y[calibration_mask]
        x_test, y_test = X[test_mask], y[test_mask]
        if not len(y_test) or not len(y_cal):
            raise RuntimeError(f"year block missing from outcomes: calibration={calibration_year}, heldout={heldout_year}")
        is_in_range = emulator.in_range(x_test)
        in_range = np.asarray([emulator.in_range(row) for row in x_test], dtype=bool)
        heldout_in_range.extend(in_range.tolist())
        excluded = int((~in_range).sum())
        x_test, y_test = x_test[in_range], y_test[in_range]
        if not len(y_test):
            excluded_years.append(heldout_year)
            continue
        prediction_start = perf_counter()
        predicted, (lower, upper) = emulator.predict(x_test)
        emulator_prediction_seconds += perf_counter() - prediction_start
        candidate_coverage.extend(((y_test >= lower) & (y_test <= upper)).tolist())
        q_hat = max(float((upper[0] - lower[0]) / 2.0), 1e-12)
        candidate_sd = q_hat / 1.6448536269514722
        candidate_scores = np.asarray([
            _normal_crps(float(mean), candidate_sd, float(observed))
            for mean, observed in zip(predicted, y_test, strict=True)
        ])

        multiplier_draws = calibrated_multiplier_draws(
            y, years, fit_seasons=fit_years,
            generic_yields_by_season={year: generic_yields[year] for year in fit_years},
            seed=seed + 1000 + fold_idx, n_bootstrap=1000,
        )
        multiplier_cal_draws = multiplier_draws * generic_yields[calibration_year]
        generic_cal_crps = float(np.mean(np.abs(y_cal - generic_yields[calibration_year])))
        multiplier_cal_crps = float(np.mean([
            _ensemble_crps(multiplier_cal_draws, value) for value in y_cal
        ]))
        selected_baseline = "MULTIPLIER" if multiplier_cal_crps <= generic_cal_crps else "GENERIC"
        if selected_baseline == "MULTIPLIER":
            base_mean = float(np.mean(multiplier_draws) * generic_yields[heldout_year])
            base_draws = multiplier_draws * generic_yields[heldout_year]
            base_scores = np.asarray([_ensemble_crps(base_draws, value) for value in y_test])
        else:
            base_mean = generic_yields[heldout_year]
            base_scores = np.abs(y_test - base_mean)
        baseline_predictions.extend([base_mean] * len(y_test))
        candidate_predictions.extend(predicted.tolist())
        heldout_y.extend(y_test.tolist())
        heldout_year_rows.extend([heldout_year] * len(y_test))
        candidate_crps_values.extend(candidate_scores.tolist())
        baseline_crps_values.extend(base_scores.tolist())
        fold_metrics.append({
            "heldout_year": heldout_year,
            "fit_years": list(fit_years),
            "calibration_year": calibration_year,
            "selected_best_simpler_baseline": selected_baseline,
            "candidate_rmse_t_ha": float(np.sqrt(np.mean(np.square(predicted - y_test)))),
            "baseline_rmse_t_ha": float(np.sqrt(np.mean(np.square(base_mean - y_test)))),
            "candidate_crps_t_ha": float(np.mean(candidate_scores)),
            "baseline_crps_t_ha": float(np.mean(base_scores)),
            "candidate_interval_coverage90": float(np.mean((y_test >= lower) & (y_test <= upper))),
            "heldout_scenarios": len(y_test),
            "excluded_out_of_range": excluded,
            "heldout_in_range": is_in_range,
            "emulator_version_hash": emulator.version_hash,
        })

    if not heldout_y:
        raise RuntimeError("INSUFFICIENT_EVIDENCE: no in-range held-out cases")
    observed = np.asarray(heldout_y)
    baseline = np.asarray(baseline_predictions)
    candidate = np.asarray(candidate_predictions)
    heldout_year_array = np.asarray(heldout_year_rows)
    candidate_rmse = float(np.sqrt(np.mean(np.square(candidate - observed))))
    baseline_rmse = float(np.sqrt(np.mean(np.square(baseline - observed))))
    candidate_crps = float(np.mean(candidate_crps_values))
    baseline_crps = float(np.mean(baseline_crps_values))
    coverage = float(np.mean(candidate_coverage))
    skill = 1.0 - candidate_rmse / baseline_rmse if baseline_rmse > 0 else None
    skill_ci = year_blocked_skill_interval(
        observed, baseline, candidate, heldout_year_array, seed=seed + 2, n_bootstrap=4000,
    )
    sample_gate = len(y) >= 300
    year_block_gate = len(set(heldout_year_rows)) >= MIN_HELDOUT_YEARS
    crps_gate = candidate_crps <= 0.95 * baseline_crps
    rmse_gate = candidate_rmse <= 1.10 * baseline_rmse
    coverage_gate = 0.80 <= coverage <= 0.97
    skill_gate = skill is not None and skill > 0 and skill_ci[0] > 0
    simulator_sanity = bool(np.isfinite(y).all() and np.all(y >= 0.0))
    input_range_gate = all(heldout_in_range)
    promotion_decision = evaluate_candidate(
        parent_crps={"yield": baseline_crps}, candidate_crps={"yield": candidate_crps},
        parent_rmse={"yield": baseline_rmse}, candidate_rmse={"yield": candidate_rmse},
        coverage90=coverage, n_seasons=len(set(heldout_year_rows)), n_points=len(observed),
        physical_sanity=simulator_sanity and input_range_gate, parameter_sd_change=None,
    )
    gate_reasons = list(promotion_decision.reasons)
    if not sample_gate:
        gate_reasons.append(f"simulator plot-season count below 300: measured {len(y)}")
    if not year_block_gate:
        gate_reasons.append(f"fewer than {MIN_HELDOUT_YEARS} held-out year blocks")
    if skill is None or skill <= 0 or skill_ci[0] <= 0:
        gate_reasons.append("D1 year-blocked skill interval is not strictly positive")
    gates_pass = not gate_reasons
    # No prior promoted emulator exists, so stability is explicitly not evaluable.
    promotion = "PROMOTED" if gates_pass else "NOT PROMOTED: " + "; ".join(dict.fromkeys(gate_reasons))
    simulator_per_outcome = simulator_seconds / len(y)
    emulator_per_outcome = emulator_prediction_seconds / len(observed)
    speedup = simulator_per_outcome / emulator_per_outcome if emulator_per_outcome else None
    simulator_hash = run_manifests[0]["simulator_hash"]
    weather_hash = hashlib.sha256((GOLDEN / "tunis_climate.csv").read_bytes()).hexdigest()
    prior_hash = hashlib.sha256(json.dumps(BOUNDS, separators=(",", ":")).encode()).hexdigest()
    source_hasher = hashlib.sha256()
    for source_file in (
        ROOT / "experiments" / "benchmark_real_aquacrop_emulator.py",
        ROOT / "farm_twin" / "emulator" / "fast_twin.py",
        ROOT / "farm_twin" / "calibration" / "promotion_gate.py",
        ROOT / "farm_twin" / "models" / "crop" / "engine.py",
    ):
        source_hasher.update(source_file.name.encode())
        source_hasher.update(source_file.read_bytes())
    source_hash = source_hasher.hexdigest()
    fit_observations_across_folds = sum(len(item["fit_years"]) * n_scenarios for item in fold_metrics)
    try:
        commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, check=True,
                                text=True, timeout=2).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        commit = None
    report = {
        "benchmark": "aquacrop_fasttwin_forward_year_blocked_d1",
        "created_utc": pd.Timestamp.now(tz="UTC").isoformat(),
        "n_scenarios": n_scenarios, "n_plot_seasons": len(y), "seed": seed,
        "data_source": "bundled Tunis climate fixture tests/golden/tunis_climate.csv; no network weather used",
        "weather_date_range": [weather_first_date.isoformat(), last_date.isoformat()],
        "simulated_crop_year_range": [unique_years[0], unique_years[-1]],
        "weather_missing_values": int(weather.isna().sum().sum()),
        "season_blocks_available": unique_years,
        "n_heldout_year_blocks": len(set(heldout_year_rows)),
        "simulator": "AquaCrop-OSPy", "simulator_version": importlib.metadata.version("aquacrop"),
        "simulator_hash": simulator_hash, "code_commit": commit, "source_code_hash": source_hash,
        "data_hash": weather_hash, "prior_hash": prior_hash,
        "features": FEATURES, "target": "dry_yield_t_ha",
        "feature_timing": "Realized seasonal weather summaries are available only for hindcast/post-season emulator use; this is not a pre-season forecast evaluation.",
        "split": {"method": "forward chained whole crop-year blocks", "min_fit_years": MIN_FIT_YEARS,
                  "calibration_years_per_fold": 1, "heldout_year_blocks": [item["heldout_year"] for item in fold_metrics]},
        "fit_observations_across_folds": fit_observations_across_folds,
        "calibration_observations_across_folds": n_scenarios * len(folds),
        "n_heldout": len(observed),
        "baseline_ladder": list(BASELINE_LADDER),
        "parameter_bounds": BOUNDS,
        "seed_manifest": {"design": seed, "fold_models": [seed + idx for idx in range(len(folds))],
                          "multiplier_bootstraps": [seed + 1000 + idx for idx in range(len(folds))],
                          "year_block_ci": seed + 2},
        "heldout_in_range": input_range_gate, "heldout_coverage": coverage, "heldout_rmse_t_ha": candidate_rmse,
        "excluded_out_of_range_years": excluded_years,
        "heldout_crps_t_ha": candidate_crps,
        "calibrated_multiplier_baseline": {
            "implementation": "least-squares f_hat = argmin_f sum((y - f * AquaCrop_generic)^2)",
            "selection": "each forward fold selects GENERIC vs MULTIPLIER using only that fold's calibration year",
            "generic_crop_yield_by_harvest_year_t_ha": generic_yields,
            "heldout_rmse_t_ha": baseline_rmse,
            "heldout_crps_t_ha": baseline_crps,
            "year_blocked_fold_baselines": [item["selected_best_simpler_baseline"] for item in fold_metrics],
        },
        "d1_comparison": {
            "comparison_baseline": "best simpler baseline selected on each calibration year from GENERIC vs MULTIPLIER",
            "skill_score": skill,
            "paired_year_blocked_bootstrap_95pct_skill_interval": list(skill_ci),
            "candidate_rmse_t_ha": candidate_rmse,
            "baseline_rmse_t_ha": baseline_rmse,
            "candidate_crps_t_ha": candidate_crps,
            "baseline_crps_t_ha": baseline_crps,
            "candidate_coverage90": coverage,
            "baseline_coverage90": None,
            "gates": {
                "several_hundred_simulator_plot_seasons": {"pass": sample_gate, "measured": len(y), "minimum_used": 300},
                "at_least_ten_forward_heldout_year_blocks": {"pass": year_block_gate, "measured": len(set(heldout_year_rows))},
                "positive_year_blocked_rmse_skill_ci": {"pass": skill_gate, "measured": skill, "ci95": list(skill_ci)},
                "candidate_crps_at_least_5pct_better": {"pass": crps_gate},
                "candidate_rmse_not_over_10pct_worse": {"pass": rmse_gate},
                "candidate_interval_coverage_0_80_to_0_97": {"pass": coverage_gate},
                "simulator_output_physical_sanity": {"pass": simulator_sanity},
                "all_heldout_features_within_training_range": {"pass": input_range_gate},
                "promotion_gate": {"pass": promotion_decision.promote, "reasons": list(promotion_decision.reasons)},
            },
            "available_metrics_pass": gates_pass,
            "promotion": promotion,
            "uncertainty_limit": "Year-block bootstrap resamples complete held-out years; crop scenarios within a selected year stay paired and clustered.",
            "prior_parameter_stability": "NOT EVALUABLE: no prior promoted FastTwin version exists; promotion denied by policy.",
            "heldout_year_block_metrics": fold_metrics,
        },
        "simulator_total_seconds": simulator_seconds,
        "simulator_seconds_per_plot_season": simulator_per_outcome,
        "emulator_seconds_for_heldout_batch": emulator_prediction_seconds,
        "emulator_seconds_per_plot_season": emulator_per_outcome,
        "measured_speedup": speedup,
        "simulator_seconds_note": "Wall-clock for reference runs over all bundled complete wheat seasons; same host/run.",
        "emulator_seconds_note": "Prediction-only batch wall-clock; excludes training and calibration.",
        "fasttwin_version_hashes_by_fold": [item["emulator_version_hash"] for item in fold_metrics],
        "promotion": promotion,
        "generic_baseline_simulator_seconds": generic_baseline_seconds,
        "field_validation": False, "simulator_runs": run_manifests,
    }
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    out_path = OUTPUT_DIR / f"d1_year_blocked_aquacrop_fasttwin_{n_scenarios}_{seed}.json"
    out_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--scenarios", type=int, default=50)
    parser.add_argument("--seed", type=int, default=181)
    args = parser.parse_args()
    print(json.dumps(run_benchmark(args.scenarios, args.seed), indent=2))
