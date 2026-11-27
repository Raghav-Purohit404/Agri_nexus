"""tests/test_optimization.py

Tests for Wave 4A Decision, Finance, Sensitivity & VOI:
- CVaR MILP prototype (obj=2.98, mean=5.379, cvar=0.581) & lambda=0 == EV optimum
- Finance golden: NPV=137.24, IRR=15.24%, EMI=8885
- VOI: EVSI <= EVPI, EVPI == 0 for dominant decision
- Ishigami Sobol indices recovered within +/-0.03 at N=2^14
- SobolMeasurementRanker conforms to MeasurementRanker Protocol
"""

from __future__ import annotations

import numpy as np
import pytest

from farm_twin.halo.interfaces import MeasurementRanker
from farm_twin.halo.types import CalibrationMeta, MeasurementCandidate, Modality, PosteriorResult
from farm_twin.models.finance.cashflow import emi, irr, npv
from farm_twin.optimization.milp_cvar import solve_enumerated
from farm_twin.uncertainty.sensitivity import ishigami, sobol_jansen
from farm_twin.voi.value_of_information import SobolMeasurementRanker, evpi, evsi, value_of_information


def test_cvar_milp_prototype_and_lambda_zero() -> None:
    """Spec Digest 3.11: 3x3x50 prototype gives obj~2.98, mean~5.379, cvar~0.581; lambda=0 == EV."""
    rng = np.random.default_rng(7)
    S = 50
    base = np.array([[3.0, 1.0, 2.5], [2.5, 0.8, 2.0], [2.0, 3.0, 2.8]])
    vol = np.array([[1.5, 0.2, 0.9], [1.5, 0.2, 0.9], [1.5, 0.2, 0.9]])
    pay = base[:, :, None] * (1.0 + vol[:, :, None] * rng.standard_normal((1, 1, S)) * np.array([1.0, 0.1, 0.5])[None, :, None])
    capex = np.array([[0.1, 2.0, 3.0]] * 3)

    res = solve_enumerated(pay, capex, budget=5.0, alpha=0.8, risk_lambda=0.5)
    assert res.status == "optimal"
    assert res.objective == pytest.approx(2.98, abs=0.02)
    assert res.expected_npv == pytest.approx(5.379, abs=0.02)
    assert res.cvar == pytest.approx(0.581, abs=0.02)
    assert res.cvar <= res.expected_npv

    res_ev = solve_enumerated(pay, capex, budget=5.0, alpha=0.8, risk_lambda=0.0)
    assert res_ev.objective == pytest.approx(res_ev.expected_npv)
    assert res_ev.expected_npv >= res.expected_npv - 1e-9


def test_finance_npv_irr_emi_goldens() -> None:
    """Spec Digest 3.11: NPV=137.24, IRR=15.24%, EMI=8885."""
    cfs = [-1000.0, 300.0, 300.0, 300.0, 300.0, 300.0]
    assert npv(cfs, 0.10) == pytest.approx(137.24, abs=0.02)
    assert irr(cfs) == pytest.approx(0.1524, abs=0.001)
    assert emi(100_000.0, 0.12, years=1) == pytest.approx(8885.0, abs=1.0)


def test_voi_and_measurement_ranker() -> None:
    """EVSI <= EVPI, EVPI=0 for dominant decision, SobolMeasurementRanker implements Protocol."""
    u_dom = np.array([[10.0, 12.0, 11.0], [5.0, 6.0, 4.0]])
    assert evpi(u_dom) == pytest.approx(0.0)

    rng = np.random.default_rng(42)
    u = np.array([[10.0, 0.0], [4.0, 5.0]])
    g = np.array([1.0, -1.0])
    p_evpi = evpi(u)
    p_evsi = evsi(u, g, noise_sd=0.5, rng=rng, replicates=400)
    assert 0.0 <= p_evsi <= p_evpi + 1e-6
    voi = value_of_information(u, g, noise_sd=0.5, cost=0.5, rng=rng, replicates=400)
    assert voi.evsi <= voi.evpi

    ranker = SobolMeasurementRanker(sensitivities={"SOIL_MOISTURE": 0.6, "SAT_COVER": 0.2})
    assert isinstance(ranker, MeasurementRanker)
    post = PosteriorResult(
        draws=[[1.0, 2.0], [1.4, 2.5]],
        calibration_meta=CalibrationMeta("d", "s", "p", "o", "c"),
    )
    cands = [
        MeasurementCandidate(type=Modality.SAT_COVER, zone="z1", time=30.0, cost=500.0, labour=0.5, delay=2.0),
        MeasurementCandidate(type=Modality.SOIL_MOISTURE, zone="z1", time=30.0, cost=300.0, labour=1.0, delay=1.0),
    ]
    ranked = ranker.rank(cands, post)
    assert ranked[0].candidate.type == Modality.SOIL_MOISTURE


def test_ishigami_sobol_within_003() -> None:
    """Spec Digest 3.10: Ishigami S1=(0.314, 0.442, 0.000), ST=(0.558, 0.442, 0.244) within +/-0.03."""
    bounds = np.array([[-np.pi, np.pi]] * 3)
    res = sobol_jansen(ishigami, bounds, n=2**14, rng=np.random.default_rng(7))
    assert np.allclose(res.first_order, [0.314, 0.442, 0.000], atol=0.03)
    assert np.allclose(res.total_order, [0.558, 0.442, 0.244], atol=0.03)
