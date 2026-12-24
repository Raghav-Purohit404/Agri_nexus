import pytest

from farm_twin.research.adaptive_climate import forecasts, nested_evaluation


def test_forecasts_are_causal_and_weights_normalized():
    rain = {y: float(20 + y % 7) for y in range(1980, 2020)}
    original = forecasts(rain, windows=(3, 5, 10))
    changed = forecasts({**rain, 2010: 9000.0, 2019: 8000.0}, windows=(3, 5, 10))
    for a, b in zip(original, changed):
        assert sum(a.weights) == pytest.approx(1)
        assert min(a.weights) >= 0
        if a.year <= 2010:
            assert a.prediction == b.prediction
            assert a.weights == b.weights


def test_nested_selection_does_not_use_test_outcomes():
    rain = {y: float(20 + y % 7) for y in range(1980, 2020)}
    a = nested_evaluation(rain, first_test_year=2000, windows=(3, 5, 10))
    b = nested_evaluation({**rain, 2010: 9999.0}, first_test_year=2000, windows=(3, 5, 10))
    assert a["rows"] and b["rows"]
    for left, right in zip(a["rows"], b["rows"]):
        if left["year"] <= 2010:
            assert left["prediction"] == right["prediction"]
            assert left["baseline_window"] == right["baseline_window"]


def test_missing_year_resets_and_invalid_inputs_fail():
    assert forecasts({2000: 1, 2002: 2}, windows=(2,)) == []
    with pytest.raises(ValueError):
        forecasts({2000: -1})
