from datetime import date, timedelta
import json
from math import log

import pytest

from farm_twin.research.calibration import fit_calibration
from farm_twin.research.climate_benchmark import (
    AnnualRain, available_index, compare_climatologies, open_meteo_annual,
)
from farm_twin.research.pheno import OnsetRecord, empirical_calendar, onset_log_probability


@pytest.mark.parametrize("method", ["logistic", "isotonic"])
def test_calibration_is_bounded_and_rejects_invalid_inputs(method):
    model = fit_calibration([.1, .2, .6, .9], [0, 0, 1, 1], method=method)
    result = model.predict([0., .5, 1.])
    assert all(0 <= p <= 1 for p in result)
    assert result == sorted(result)
    with pytest.raises(ValueError):
        model.predict([float("nan")])
    with pytest.raises(ValueError):
        fit_calibration([.2, .4], [0, 0], method=method)


def test_isotonic_ties_and_unknown_method():
    model = fit_calibration([.2, .2, .8], [0, 1, 1], method="isotonic")
    assert model.predict([.2])[0] == pytest.approx(.5)
    with pytest.raises(ValueError):
        fit_calibration([.1, .9], [0, 1], method="unknown")


@pytest.mark.parametrize(("record", "expected"), [
    (OnsetRecord("exact", 1, 1), .4),
    (OnsetRecord("interval", 0, 1), .6),
    (OnsetRecord("left", None, 0), .2),
    (OnsetRecord("right", 0, None), .8),
    (OnsetRecord("missing", None, None), 1.),
])
def test_censoring_likelihood(record, expected):
    assert onset_log_probability((.2, .5), record) == pytest.approx(log(expected))


def test_censoring_invalid_and_empirical_tail():
    with pytest.raises(ValueError):
        onset_log_probability((.2, .5), OnsetRecord("exact", 0, 1))
    p = empirical_calendar((OnsetRecord("exact", 0, 0), OnsetRecord("missing", None, None)),
                           2, smoothing=1)
    assert p == pytest.approx((.5, .25, .25))


def test_climatology_common_origins_and_index_availability():
    records = [AnnualRain("a", year, 10.) for year in range(2000, 2005)]
    scores = compare_climatologies(records, windows=(2, 3))
    assert scores["2"]["n"] == 2
    assert scores["3"]["rmse"] == 0
    assert available_index({2020: (1., 2021)}, target=2020, issue=2020) is None
    assert available_index({2020: (1., 2021)}, target=2020, issue=2021) == 1
    with pytest.raises(ValueError):
        compare_climatologies(records + records[:1], windows=(2,))


def test_daily_annual_import_requires_complete_year(tmp_path):
    start = date(2020, 1, 1)
    days = [(start + timedelta(days=i)).isoformat() for i in range(366)]
    data = {"daily_units": {"precipitation_sum": "mm"},
            "daily": {"time": days + ["2021-01-01"], "precipitation_sum": [1.] * 367}}
    path = tmp_path / "weather.json"
    path.write_text(json.dumps(data), encoding="utf8")
    records, digest = open_meteo_annual(path, "test")
    assert records == [AnnualRain("test", 2020, 366.)]
    assert len(digest) == 64
    data["daily"]["time"][1] = days[0]
    path.write_text(json.dumps(data), encoding="utf8")
    with pytest.raises(ValueError):
        open_meteo_annual(path, "test")
