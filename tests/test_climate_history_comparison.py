from farm_twin.research.adaptive_climate import compare_histories


def test_history_comparisons_separate_origins_and_are_causal():
    rain = {y: float(y % 9 + 10) for y in range(1990, 2020)}
    result = compare_histories(rain, windows=(3, 10))
    assert result["all_eligible"]["window_3"]["years"] == 27
    assert result["all_eligible"]["window_10"]["years"] == 20
    assert result["common"]["window_3"]["years"] == 20
    assert result["common"]["window_10"]["years"] == 20
    assert result["common"]["window_3"]["rmse"] is not None


def test_history_comparison_missing_years_and_empty():
    result = compare_histories({2000: 1., 2002: 2.}, windows=(2,))
    assert result["all_eligible"]["window_2"]["years"] == 0
    assert result["common"]["window_2"]["rmse"] is None
