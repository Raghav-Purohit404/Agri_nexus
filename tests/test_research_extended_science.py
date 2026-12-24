"""Numerical invariants for expanded research workflows."""
import numpy as np
import pytest

from farm_twin.research.circuit_experiment import train_circuit
from farm_twin.research.climate_benchmark import AnnualRain, available_index, compare_climatologies
from farm_twin.research.noaa import parse_nino34, nino34_cache
from farm_twin.research.orchard import exposure_conclusion
from farm_twin.research.profiling import Profile
from farm_twin.research.response_belief import ResponseMechanism


def test_climate_indices_and_no_future_years():
    records = [AnnualRain("west", y, float(y-2000)) for y in range(2001, 2008)]
    scores = compare_climatologies(records, windows=(2, 3))
    assert scores["2"]["n"] == scores["3"]["n"] == 4
    assert available_index({2024: (.5, 2025)}, target=2024, issue=2024) is None
    assert exposure_conclusion(anomaly=True, exposed=True)["estimated_yield_loss"] is None


def test_noaa_parser_and_offline_cache(tmp_path):
    import hashlib
    import json
    raw = b"Date, NINA34 missing value -99.99\n2020-01-01,1.2\n2020-02-01,-99.99\n"
    h = hashlib.sha256(raw).hexdigest()
    (tmp_path / (h+".csv")).write_bytes(raw)
    (tmp_path / (h+".json")).write_text(json.dumps({"source": "synthetic"}))
    assert parse_nino34(raw.decode())[1][1] is None
    assert len(nino34_cache(tmp_path, offline_hash=h)["rows"]) == 2
    with pytest.raises(ValueError):
        parse_nino34("wrong,header\n")


def test_response_and_circuit_budget():
    mechanism = ResponseMechanism((.9, .1), (.8, .2), .1)
    assert mechanism.update((.5, .5), response="expired")[1] == pytest.approx(.9)
    fit = train_circuit(np.array([1., 2., 3., 4.]), bits=2, depth=1, seed=3,
                        entangle=True, max_evaluations=20)
    assert fit.evaluations <= 20 and fit.probabilities.sum() == pytest.approx(1)
    assert Profile().finish()["wall_seconds"] >= 0
