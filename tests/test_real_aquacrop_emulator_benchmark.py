"""Tests for the reproducible real AquaCrop emulator benchmark helpers."""
import numpy as np
import pandas as pd
import pytest

from experiments.benchmark_real_aquacrop_emulator import (
    build_scenario_design,
    calibrated_multiplier_draws,
    forward_year_block_folds,
    multiplier_predictive_summary,
    paired_skill_score_interval,
    season_features,
    year_blocked_skill_interval,
)


def test_real_benchmark_design_is_seeded_and_within_crop_bounds():
    first = build_scenario_design(8, seed=42)
    second = build_scenario_design(8, seed=42)
    assert np.array_equal(first, second)
    assert first.shape == (8, 3)
    assert np.all((first[:, 0] >= 0.90) & (first[:, 0] <= 0.99))
    assert np.all((first[:, 1] >= 12.0) & (first[:, 1] <= 18.0))
    assert np.all((first[:, 2] >= 0.005) & (first[:, 2] <= 0.010))


def test_season_features_use_only_the_selected_seasons_daily_forcing():
    weather = pd.DataFrame({
        "date": pd.to_datetime(["2000-10-01", "2000-10-02", "2001-10-01"]),
        "tmin_c": [10.0, 12.0, 30.0],
        "tmax_c": [20.0, 24.0, 40.0],
        "rain_mm": [1.0, 2.0, 100.0],
        "et0_mm": [3.0, 4.0, 50.0],
    })
    result = season_features(weather, ["2000-10-01", "2000-10-02"])
    assert result == (3.0, 7.0, 16.5)


def test_calibrated_multiplier_prediction_interval_uses_posterior_draws():
    result = multiplier_predictive_summary(
        np.array([1.8, 2.0, 2.2]), baseline_yield_t_ha=4.0, n_predictions=3,
    )
    assert result["mean_t_ha"] == 8.0
    assert result["sd_t_ha"] == np.std([7.2, 8.0, 8.8], ddof=1)
    assert result["lower90_t_ha"] < result["mean_t_ha"] < result["upper90_t_ha"]


def test_calibrated_multiplier_fit_excludes_nontraining_season():
    seasons = np.array([0, 0, 1, 1])
    targets = np.array([10.0, 12.0, 200.0, 220.0])
    draws = calibrated_multiplier_draws(
        targets, seasons, fit_seasons=(0,), generic_yields_by_season={0: 5.0}, seed=2, n_bootstrap=80,
    )
    assert np.all((draws >= 2.0) & (draws <= 2.4))


def test_paired_skill_score_bootstrap_uses_matched_simulator_outcomes_and_seed():
    observed = np.array([4.0, 5.0, 6.0, 7.0, 8.0])
    baseline = observed + 1.0
    candidate = observed + 0.1
    first = paired_skill_score_interval(observed, baseline, candidate, seed=19, n_bootstrap=200)
    second = paired_skill_score_interval(observed, baseline, candidate, seed=19, n_bootstrap=200)
    assert first == second
    assert first[0] > 0
    with pytest.raises(ValueError, match="identical shape"):
        paired_skill_score_interval(observed, baseline, candidate[:-1], seed=19, n_bootstrap=20)


def test_forward_year_folds_keep_future_seasons_out_of_training():
    folds = forward_year_block_folds(list(range(2000, 2012)), min_train_years=3)
    assert len(folds) == 8
    first = folds[0]
    assert first == {"fit_years": [2000, 2001, 2002], "calibration_year": 2003, "heldout_year": 2004}
    for fold in folds:
        assert max(fold["fit_years"]) < fold["calibration_year"] < fold["heldout_year"]


def test_year_blocked_skill_interval_resamples_whole_paired_year_blocks():
    years = np.repeat([2000, 2001, 2002, 2003], 3)
    observed = np.array([1, 2, 3, 8, 9, 10, 2, 3, 4, 7, 8, 9], dtype=float)
    baseline = observed + 1.0
    candidate = observed + 0.1
    first = year_blocked_skill_interval(observed, baseline, candidate, years, seed=91, n_bootstrap=300)
    second = year_blocked_skill_interval(observed, baseline, candidate, years, seed=91, n_bootstrap=300)
    assert first == second
    assert 0 < first[0] < first[1]
    with pytest.raises(ValueError, match="at least two year blocks"):
        year_blocked_skill_interval(observed, baseline, candidate, np.ones(len(years)), seed=91)
