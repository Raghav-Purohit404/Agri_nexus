import pytest

from farm_twin.research.climate_benchmark import AnnualRain, regional_history_comparison


def test_regional_histories_do_not_mix_regions():
    records = [AnnualRain("a", y, 10.) for y in range(2000, 2005)]
    records += [AnnualRain("b", y, 100.) for y in range(2000, 2004)]
    result = regional_history_comparison(records, windows=(2, 4))
    assert result["a"]["common"]["window_4"]["years"] == 1
    assert result["b"]["common"]["window_4"]["years"] == 0
    assert result["a"]["all_eligible"]["window_2"]["rmse"] == 0


def test_regional_duplicate_rejected():
    with pytest.raises(ValueError):
        regional_history_comparison([AnnualRain("a", 2000, 1.)] * 2)
