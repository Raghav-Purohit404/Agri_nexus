import pytest
from lab_solution import summarize

def test_quantiles_probability_and_lower_tail_cvar():
    result = summarize(list(range(1, 101)), threshold=10, alpha=0.95)
    assert result["mean"] == pytest.approx(50.5)
    assert result["q05"] == pytest.approx(5.95)
    assert result["q50"] == pytest.approx(50.5)
    assert result["q95"] == pytest.approx(95.05)
    assert result["p_below"] == pytest.approx(0.09)
    assert result["cvar_lower"] == pytest.approx(3.0)

def test_strict_threshold_and_invalid_inputs():
    result = summarize([1, 2, 3, 4], threshold=2, alpha=0.75)
    assert result["p_below"] == pytest.approx(0.25)
    assert result["cvar_lower"] == pytest.approx(1.0)
    with pytest.raises(ValueError): summarize([], threshold=1)
    with pytest.raises(ValueError): summarize([1, 2], threshold=1, alpha=1)
