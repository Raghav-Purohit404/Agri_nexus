"""tests/test_calibration_backends.py

Tests for Wave 3 Calibration Seam:
- CalibrationBackend Protocol conformance
- MultiplierBackend, AbcSmcBackend, HaloBackend stub delegating to fallback
- Identifiability rules (under-determined / uninformative obs flagged)
"""

from __future__ import annotations

import numpy as np

from farm_twin.calibration.backends import (
    AbcSmcBackend,
    HaloBackend,
    MultiplierBackend,
    check_identifiability,
)
from farm_twin.halo.interfaces import CalibrationBackend
from farm_twin.halo.types import Modality, ObservationSet, ObservationTuple


def _sample_obs_sets() -> list[ObservationSet]:
    return [
        ObservationSet(
            zone_id="z1",
            season="2024",
            observations=[
                ObservationTuple(modality=Modality.YIELD, t_days=120.0, value=3.8, sigma=0.3, zone_id="z1"),
                ObservationTuple(modality=Modality.SOIL_MOISTURE, t_days=40.0, value=0.22, sigma=0.02, zone_id="z1"),
            ],
        ),
        ObservationSet(
            zone_id="z1",
            season="2025",
            observations=[
                ObservationTuple(modality=Modality.YIELD, t_days=125.0, value=4.2, sigma=0.3, zone_id="z1"),
                ObservationTuple(modality=Modality.SOIL_MOISTURE, t_days=45.0, value=0.24, sigma=0.02, zone_id="z1"),
            ],
        ),
    ]


def test_calibration_backends_protocol_and_fit() -> None:
    """MultiplierBackend, AbcSmcBackend, and HaloBackend conform to CalibrationBackend Protocol."""
    obs = _sample_obs_sets()
    priors = {"multiplier": (1.0, 0.25), "WP": (15.0, 2.0)}
    hierarchy = {"level": "FARM", "farm_id": "f1"}

    mult = MultiplierBackend(seed=1)
    abc = AbcSmcBackend(n_particles=64, seed=1)
    halo = HaloBackend(fallback=mult)

    for backend in (mult, abc, halo):
        assert isinstance(backend, CalibrationBackend)
        res = backend.fit(obs, priors, hierarchy)
        assert res.status == "CANDIDATE"
        assert np.asarray(res.draws).shape[0] > 0
        assert len(res.marginal_summaries) >= 1

    halo_res = halo.fit(obs, priors, hierarchy)
    assert halo_res.hyper_posterior.get("delegated_to") == "MultiplierBackend"


def test_identifiability_rules() -> None:
    """Identifiability flags under-determined parameters or missing yield modality."""
    obs_sparse = [
        ObservationSet(
            zone_id="z1",
            season="2024",
            observations=[ObservationTuple(modality=Modality.SOIL_MOISTURE, t_days=30.0, value=0.2, sigma=0.02)],
        )
    ]
    report = check_identifiability(obs_sparse, ["WP", "CCx", "Zmax"])
    assert report.identifiable is False
    assert any("underdetermined" in w for w in report.warnings)
    assert any("no_yield_observations" in w for w in report.warnings)

    report_ok = check_identifiability(_sample_obs_sets(), ["multiplier"])
    assert report_ok.identifiable is True
    assert report_ok.warnings == []
