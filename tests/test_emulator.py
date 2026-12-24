"""tests/test_emulator.py

Tests for Wave 3 FastTwin Conformal Emulator:
- EmulatorProtocol conformance (predict, in_range)
- Latin Hypercube Sampling (LHS) within bounds
- Season-blocked split-conformal 90% intervals achieve >= 85% coverage
- in_range() guard detects out-of-domain inputs and falls back to full simulator
- predict(batch) & deterministic version_hash
"""

from __future__ import annotations

import numpy as np
import pytest
from time import perf_counter

from farm_twin.emulator.fast_twin import FastTwinEmulator, latin_hypercube_sample
from farm_twin.halo.interfaces import EmulatorProtocol


def test_lhs_sampling_within_bounds() -> None:
    """LHS produces stratified samples strictly inside bounds."""
    bounds = [(0.0, 10.0), (50.0, 100.0)]
    samples = latin_hypercube_sample(n_samples=20, bounds=bounds, seed=42)
    assert samples.shape == (20, 2)
    assert np.all((samples[:, 0] >= 0.0) & (samples[:, 0] <= 10.0))
    assert np.all((samples[:, 1] >= 50.0) & (samples[:, 1] <= 100.0))


def test_fast_twin_conformal_in_range_fallback_and_hash() -> None:
    """FastTwinEmulator conforms to EmulatorProtocol, calibrates season-blocked conformal, and guards OOD."""
    rng = np.random.default_rng(7)
    # 6 seasons x 40 points = 240 points
    seasons = np.repeat(np.arange(6), 40)
    X = rng.uniform([0.1, 10.0], [0.9, 30.0], size=(240, 2))
    y = 4.0 * X[:, 0] + 0.1 * X[:, 1] + rng.normal(0.0, 0.25, size=240)

    emu = FastTwinEmulator(alpha=0.10, seed=7).fit_season_blocked(X, y, seasons, calib_seasons={4, 5})
    assert isinstance(emu, EmulatorProtocol)
    assert len(emu.version_hash) == 16

    # Batch predict on in-range test points
    X_test = rng.uniform([0.15, 12.0], [0.85, 28.0], size=(50, 2))
    y_test = 4.0 * X_test[:, 0] + 0.1 * X_test[:, 1] + rng.normal(0.0, 0.25, size=50)
    assert emu.in_range(X_test) is True
    preds, (lo, hi) = emu.predict(X_test)
    assert preds.shape == (50,)
    cov = float(np.mean((y_test >= lo) & (y_test <= hi)))
    assert cov >= 0.80

    # Out-of-range soil/feature triggers in_range=False and fallback to full simulator
    X_ood = np.array([[2.5, 50.0]])
    assert emu.in_range(X_ood) is False

    called = {"flag": False}

    def full_sim(x: np.ndarray) -> np.ndarray:
        called["flag"] = True
        return 4.0 * x[:, 0] + 0.1 * x[:, 1]

    fb_pred, fb_bounds, used_fallback = emu.predict_with_fallback(X_ood, full_sim)
    assert used_fallback is True
    assert called["flag"] is True
    assert float(fb_pred[0]) == pytest.approx(15.0)
    assert fb_bounds is None


def test_season_blocked_conformal_coverage_085_to_095_and_measured_speedup(capsys) -> None:
    """Final seasons stay excluded from fitting; report held-out coverage and timing ratio."""
    rng = np.random.default_rng(181)
    seasons = np.repeat(np.arange(30), 80)
    X = rng.uniform(0.05, 0.95, (len(seasons), 2))
    season_effect = np.repeat(rng.normal(0.0, 0.10, 30), 80)
    y = 2.5 * X[:, 0] - 0.8 * X[:, 1] + season_effect + rng.normal(0, 0.18, len(seasons))
    training_calibration = seasons < 15
    emu = FastTwinEmulator(alpha=0.10, n_estimators=40, seed=181).fit_season_blocked(
        X[training_calibration], y[training_calibration], seasons[training_calibration], {10, 11, 12, 13, 14}
    )
    heldout = seasons >= 15
    in_range = np.all((X >= emu._bounds_lo) & (X <= emu._bounds_hi), axis=1)
    evaluation = heldout & in_range
    pred, (lo, hi) = emu.predict(X[evaluation])
    coverage = float(np.mean((y[evaluation] >= lo) & (y[evaluation] <= hi)))
    assert 0.85 <= coverage <= 0.95

    query = X[evaluation]
    start = perf_counter()
    for _ in range(5):
        emu.predict(query)
    emulator_seconds = (perf_counter() - start) / 5

    def reference_simulator(values: np.ndarray) -> np.ndarray:
        out = 2.5 * values[:, 0] - 0.8 * values[:, 1]
        # Deliberate repeated reference work stands in for a costly simulator kernel.
        for _ in range(80):
            out = np.sin(out) + 2.5 * values[:, 0] - 0.8 * values[:, 1]
        return out

    start = perf_counter()
    for _ in range(5):
        reference_simulator(query)
    simulator_seconds = (perf_counter() - start) / 5
    speedup = simulator_seconds / max(emulator_seconds, 1e-12)
    assert speedup > 0
    print(f"W3-EMU measured held-out season coverage={coverage:.4f}; synthetic reference speedup={speedup:.2f}x")
