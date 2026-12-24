import numpy as np
import pytest
from hypothesis import given, strategies as st

from farm_twin.research.collective import Commitment, allocate, cash_gap, inventory_balance, settle
from farm_twin.research.evaluation import group_splits, paired_interval, probability_scores, rolling_splits
from farm_twin.research.experiments.run import finance_benchmark, heat_benchmark
from farm_twin.research.heat import Action, Query, acquisition, heat_exposure, interval_likelihood, onset_distribution
from farm_twin.research.irrigation import balance, mask_weights, run_lengths, survival, toy_comparison
from farm_twin.research.response import timely_probability, update_stage
from farm_twin.research.stage_fit import StageRecord, fit_stage
from farm_twin.research.stress import born_probabilities, classical_tables, first_hit_probability, qasm, sample_born


def test_heat_boundary_and_stage():
    q = lambda r: Query(r, .04, ((.5, .5), (.5, .1)))  # noqa: E731
    kw = dict(false_alarm=1, miss=4, forecast_branches=((.5, .15), (.5, .45)))
    assert acquisition(.3, q(.65), **kw)[0] == Action.WAIT_FOR_FORECAST
    assert acquisition(.3, q(.66), **kw)[0] == Action.WAIT_FOR_FORECAST
    assert acquisition(.3, q(.67), **kw)[0] == Action.ASK_FARMER
    masses = onset_distribution((.5, .5))
    assert masses == (.5, .25, .25)
    assert interval_likelihood(masses, 0, 1) == .75
    assert heat_exposure([40, 41, 30], threshold=39, days=2, start=0, end=3)
    assert update_stage((.5, .5), (.2, .8)) == (.2, .8)
    assert timely_probability([(1, True), (2, False)], 1) == .5
    with pytest.raises(ValueError):
        timely_probability([(1, False)], 2)
    fit = fit_stage([StageRecord((0., 1., 2.), "a", 1, 2), StageRecord((0., 1., 2.), "b", None, None)], pooling_sd=1)
    assert sum(fit.predict((0., 1., 2.), "a")) == pytest.approx(1)
    assert heat_benchmark()["frontier"]


@given(st.floats(min_value=0, max_value=100, allow_nan=False), st.floats(min_value=0, max_value=1))
def test_water_conservation(volume, efficiency):
    result = balance(flow_l_s=volume, seconds=1, refill_l=3, storage_l=2, efficiency=efficiency)
    assert result.pumped_l+2 == pytest.approx(result.delivered_l+result.lost_l+result.storage_l)


def test_irrigation_exact():
    curves = ((8, 1, 1, 1, 1, 1), (5,)*6, (7, 4, 1, 1, 1, 1))
    rows = toy_comparison(curves, setup=1)
    assert np.mean(rows["online"]) == pytest.approx(13.75)
    assert np.mean(rows["unbroken"]) == pytest.approx(13.625)
    assert all(a <= b for a, b in zip(rows["online"], rows["oracle"]))
    assert sum(mask_weights(.3)) == pytest.approx(1)
    assert run_lengths((0, 1, 0, 0, 1)) == (2, 3, 1)
    assert survival([(1, True), (2, False)])[-1][1] == .5


def test_finance():
    assert finance_benchmark()["kg"] == 120
    assert allocate([Commitment("x", 100, 1)], 0)[1] == 0
    assert cash_gap([(1, 100), (2, 100)], [(2, 100)], cash=0, credit=0) == [(1, 100), (2, 100)]
    assert settle(gross=1000, advance=300, deductions=50) == 650
    inventory_balance(10, 7, 2, 1)
    with pytest.raises(ValueError):
        inventory_balance(10, 9, 2, 1)


def test_quantum_and_search():
    p = born_probabilities(np.zeros((2, 5)))
    assert p[0] == 1 and p.sum() == pytest.approx(1)
    p = born_probabilities(np.full((2, 5), .7))
    assert p.sum() == pytest.approx(1)
    assert len(sample_born(p, 12, np.random.default_rng(3), noise=.1)) == 12
    assert "qubit[5]" in qasm(np.zeros((1, 5)))
    assert first_hit_probability(1, 8) == pytest.approx(.25)
    for table in classical_tables(np.ones(32), 5).values():
        assert table.sum() == pytest.approx(1)


def test_blocked_evaluation():
    assert probability_scores([.5, 1], [0, 1])["brier"] == .125
    assert group_splits(["a", "a", "b"])[0] == ([2], [0, 1])
    assert rolling_splits([1, 2, 3], gap=1) == [([0], [2])]
    assert paired_interval([1, 2, 3], ["a", "b", "c"], seed=2).blocks == 3
    with pytest.raises(ValueError, match="INSUFFICIENT_EVIDENCE"):
        paired_interval([1, 2], ["a", "a"], seed=2)
