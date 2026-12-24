"""Numerical and optimization checks for the extended research kernels."""
import numpy as np
import pytest

from farm_twin.research.climate import daily_features, rolling_origin_climatology
from farm_twin.research.mpc import plan_irrigation
from farm_twin.research.pheno import OnsetRecord, onset_log_probability
from farm_twin.research.protocol import Protocol, evaluate_protocol
from farm_twin.research.fpo_milp import FPOInput, optimize_fpo
from farm_twin.research.calibration import fit_calibration


def test_climate_is_causal_and_missing_is_not_zero():
    rain = [1., 0., None, 8.]
    temp = [30., 40., 42., 44.]
    a = daily_features(rain, temp, window=2, heat_threshold=38, dry_threshold=1)
    b = daily_features(rain[:3]+[1000.], temp[:3]+[90.], window=2, heat_threshold=38, dry_threshold=1)
    assert a[:3] == b[:3]
    assert a[2]["rain_total"] is None and a[2]["heat_run"] == 2
    assert rolling_origin_climatology({2020: 10., 2021: 20., 2022: 900.}, years=2) == {2022: 15.}


def test_censoring_probabilities():
    hazards = (.2, .5, .5)
    assert np.exp(onset_log_probability(hazards, OnsetRecord("left", None, 1))) == pytest.approx(.6)
    assert np.exp(onset_log_probability(hazards, OnsetRecord("right", 1, None))) == pytest.approx(.4)
    assert onset_log_probability(hazards, OnsetRecord("missing", None, None)) == 0


def test_mpc_nonanticipative_and_risk():
    args = (((1., 1.), (1., 0.)), (.5, .5), ((5., 5.), (5., 5.)))
    result = plan_irrigation(*args, refill=1, slot_capacity=6, weights=(1., 1.), risk_weight=.5)
    assert result.status == "OPTIMAL"
    assert result.scenario_litres[0][0] == pytest.approx(result.scenario_litres[1][0])
    assert all(sum(slot) <= 6.000001 for s in result.scenario_litres for slot in s)
    with pytest.raises(ValueError):
        plan_irrigation(*args, refill=-1, slot_capacity=6, weights=(1., 1.))


def test_protocol_freeze_and_insufficient():
    p = Protocol(endpoint="loss", comparator="baseline", margin=.1, guardrails=("water",),
                 split="season", seeds=(1, 2), budget=10, failure_definition="loss > 1")
    assert p.fingerprint == p.fingerprint
    assert evaluate_protocol(p, [1.], ["one"])["status"] == "INSUFFICIENT_EVIDENCE"
    assert evaluate_protocol(p, [1., 1., 1.], ["a", "b", "c"])["status"] == "SYNTHETIC_BENCHMARK"


def test_fpo_inventory_and_liquidity_solver():
    data = FPOInput(gaps=(100., 100.), harvest=np.array([[[[3.], [0.]], [[2.], [0.]]]]),
                    price=np.array([[[100.], [100.]]]), probabilities=(1.,), capital=100.,
                    credit=0., storage=5., transport=(5., 5.), demand=(3., 2.),
                    payment_delay=1, spoilage=.1, penalty=100.)
    result = optimize_fpo(data)
    assert result.status == "OPTIMAL"
    assert result.advances and sum(result.advances) <= 100.000001


@pytest.mark.parametrize("method", ["logistic", "isotonic"])
def test_calibration_is_monotone(method):
    model = fit_calibration([.1, .2, .7, .8], [0, 0, 1, 1], method=method)
    low, high = model.predict([.15, .75])
    assert 0 <= low < high <= 1
