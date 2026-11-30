"""tests/test_soil_kriging.py

Tests for Wave 3 Spatial Soil GP / Kriging:
- Exact interpolation / low error at observed points
- Uncertainty (std) grows away from sample points
- Leave-one-out cross-validation (LOO CV) metrics
"""

from __future__ import annotations

import numpy as np
import pytest

from farm_twin.gis.soil_kriging import SoilKrigingGP


def test_soil_kriging_gp_fit_predict_and_loo_cv() -> None:
    """SoilKrigingGP interpolates smooth soil field, increases uncertainty away from points, and runs LOO CV."""
    rng = np.random.default_rng(12)
    coords = rng.uniform(0.0, 100.0, size=(16, 2))
    # Smooth synthetic soil OC (%) field
    values = 0.5 + 0.002 * coords[:, 0] + 0.001 * coords[:, 1]

    gp = SoilKrigingGP(length_scale=50.0, noise_std=0.02).fit(coords, values)
    mean_near, std_near = gp.predict(coords[:3])
    assert np.allclose(mean_near, values[:3], atol=0.05)

    _, std_far = gp.predict(np.array([[250.0, 250.0]]))
    assert float(std_far[0]) > float(np.mean(std_near))

    loo = gp.leave_one_out_cv()
    assert loo["rmse"] < 0.05
    assert 0.5 <= loo["coverage90"] <= 1.0


def test_loo_formula_matches_brute_force_refits() -> None:
    rng = np.random.default_rng(412)
    coords = rng.uniform(0, 40, (9, 2))
    values = 0.8 + 0.03 * coords[:, 0] - 0.01 * coords[:, 1]
    parameters = {"length_scale": 18.0, "signal_std": 0.8, "noise_std": 0.07}
    model = SoilKrigingGP(**parameters).fit(coords, values)
    residuals = []
    standardized = []
    for held_out in range(len(values)):
        keep = np.arange(len(values)) != held_out
        refit = SoilKrigingGP(**parameters).fit(coords[keep], values[keep])
        mean, sd = refit.predict(coords[[held_out]])
        residuals.append(float(values[held_out] - mean[0]))
        standardized.append(abs(residuals[-1]) <= 1.645 * float(sd[0]))
    result = model.leave_one_out_cv()
    assert result["rmse"] == pytest.approx(float(np.sqrt(np.mean(np.square(residuals)))), abs=1e-10)
    assert result["mae"] == pytest.approx(float(np.mean(np.abs(residuals))), abs=1e-10)
    assert result["coverage90"] == pytest.approx(float(np.mean(standardized)), abs=1e-12)
