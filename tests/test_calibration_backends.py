"""tests/test_calibration_backends.py

Tests for Wave 3 Calibration Seam:
- CalibrationBackend Protocol conformance
- MultiplierBackend, AbcSmcBackend, HaloBackend stub delegating to fallback
- Identifiability rules (under-determined / uninformative obs flagged)
"""

from __future__ import annotations

import numpy as np
import pytest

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


def test_plot_level_requires_five_observations_per_parameter_and_contraction_below_twenty_percent() -> None:
    obs = _sample_obs_sets()
    insufficient = check_identifiability(obs, ["WP"], level="PLOT")
    assert insufficient.identifiable is False
    assert "underdetermined: 4 observations < 5 * n_parameters (5)" in insufficient.warnings[0]

    enough = [*obs, *obs[:1]]
    report = check_identifiability(
        enough, ["WP"], level="PLOT", prior_sd={"WP": 1.0}, posterior_sd={"WP": 0.85}
    )
    assert report.n_observations == 6
    assert report.identifiable is False
    assert any("not_identified_contraction:WP" in warning for warning in report.warnings)

    identified = check_identifiability(
        enough, ["WP"], level="PLOT", prior_sd={"WP": 1.0}, posterior_sd={"WP": 0.8}
    )
    assert identified.identifiable is True


def test_multiplier_conjugate_exact_formula() -> None:
    """MultiplierBackend posterior mean matches exact Normal-Normal conjugate f_hat formula."""
    obs = _sample_obs_sets()  # yields 3.8, 4.2 with sigma=0.3, baseline=4.0 -> ratios 0.95, 1.05
    mu0, sd0 = 1.0, 0.25
    sig_ratio = 0.3 / 4.0
    prec0 = 1.0 / (sd0**2)
    prec_lik = 2.0 / (sig_ratio**2)
    expected_mean = (prec0 * mu0 + (0.95 + 1.05) / (sig_ratio**2)) / (prec0 + prec_lik)

    backend = MultiplierBackend(n_draws=2000, baseline_yield_t_ha=4.0, seed=7)
    res = backend.fit(obs, {"multiplier": (mu0, sd0)}, {"level": "FARM"})
    assert res.marginal_summaries["multiplier"]["mean"] == pytest.approx(expected_mean, abs=0.005)
