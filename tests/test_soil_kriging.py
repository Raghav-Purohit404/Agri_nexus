"""tests/test_soil_kriging.py

Tests for Wave 3 Spatial Soil GP / Kriging:
- Exact interpolation / low error at observed points
- Uncertainty (std) grows away from sample points
- Leave-one-out cross-validation (LOO CV) metrics
"""

from __future__ import annotations

import numpy as np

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
