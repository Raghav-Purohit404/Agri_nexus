import numpy as np
import pytest

from farm_twin.calibration.promotion_gate import evaluate_candidate, residual_promotion_gate
from farm_twin.emulator.fast_twin import FastTwinEmulator
from farm_twin.ml.residual import train_residual
from farm_twin.optimization.milp_cvar import minimax_regret_enumerated, solve_enumerated


def test_fast_twin_hash_tracks_targets_and_rejects_ood():
    x = np.arange(12., dtype=float).reshape(6, 2)
    seasons = np.array([0, 0, 0, 0, 1, 1])
    first = FastTwinEmulator(n_estimators=2).fit_season_blocked(x, x[:, 0], seasons, {1})
    second = FastTwinEmulator(n_estimators=2).fit_season_blocked(x, -x[:, 0], seasons, {1})
    assert first.version_hash != second.version_hash
    with pytest.raises(ValueError, match="outside"):
        first.predict([[100., 100.]])
    assert not first.in_range([[float("nan"), 0.]])
    assert not first.in_range([[1.]])


def test_noncontiguous_options_and_budget_feasible_regret():
    payoff = np.array([[[np.nan, np.nan], [10., 10.], [100., 100.]]])
    capex = np.array([[np.inf, 1., 10.]])
    assert solve_enumerated(payoff, capex, 2.).option_indices == (1,)
    robust = minimax_regret_enumerated(payoff, capex, 2.)
    assert robust.option_indices == (1,)
    assert robust.objective == pytest.approx(0.)


def test_promotion_requires_matching_finite_metrics_and_seasons():
    assert not evaluate_candidate({"a": 1.}, {"a": float("nan")}, {"a": 1.}, {"a": .8},
                                  .9, 2, 10, True, .1).promote
    assert not evaluate_candidate({"a": 1.}, {"a": .8}, {"a": 1.}, {"a": .8},
                                  .9, 1, 100, True, .1).promote


def test_residual_training_and_promotion_require_independent_plot_seasons():
    x = np.zeros((299, 2))
    model = train_residual(x, x[:, 0], x[:, 0], seasons=np.arange(299), plot_ids=np.zeros(299))
    assert model.status == "DISABLED"
    with pytest.raises(ValueError, match="one identified outcome"):
        train_residual(x, x[:, 0], x[:, 0], seasons=np.zeros(299), plot_ids=np.zeros(299))
    predictions = {"GENERIC": (0., 3.), "MULTIPLIER": (0., 1.),
                   "CALIBRATED_PHYSICAL": (0., 2.), "HYBRID_ML": (0., 1.5)}
    heldout = {"s4": {"p": predictions}, "s5": {"p": predictions}}
    assert not residual_promotion_gate(heldout, training_seasons=("s1",), calibration_seasons=("s2",)).promote
    predictions["HYBRID_ML"] = (0., .5)
    assert residual_promotion_gate(heldout, training_seasons=("s1",), calibration_seasons=("s2",)).promote
    assert not residual_promotion_gate(heldout, training_seasons=("s4",), calibration_seasons=("s2",)).promote
