import pytest

from farm_twin.research.adaptive_climate import historical_experts


def test_experts_use_only_contiguous_past():
    rain = {2000: 10., 2001: 20., 2002: 30., 2003: 1000., 1998: 900.}
    result = historical_experts(rain, year=2003, half_life=1)
    assert result["expanding"] == 20
    assert result["median"] == 20
    assert result["window_3"] == 20
    assert result["exponential"] == pytest.approx((30+10+2.5)/1.75)
    assert "window_5" not in result
    assert result == historical_experts({**rain, 2003: 0.}, year=2003, half_life=1)


def test_experts_missing_and_invalid():
    assert historical_experts({}, year=2000) is None
    with pytest.raises(ValueError):
        historical_experts({1999: -1.}, year=2000)
    with pytest.raises(ValueError):
        historical_experts({}, year=2000, half_life=0)
