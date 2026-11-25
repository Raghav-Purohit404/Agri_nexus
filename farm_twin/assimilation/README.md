# `farm_twin.assimilation`

Stochastic Ensemble Kalman Filter (`enkf.py`) with covariance inflation, Gaspari-Cohn localisation, and external initial ensemble support for HALO posterior integration.

## Public Entry Points
- `EnsembleKalmanFilter(state_dim, ensemble_size=50, inflation=1.0, localisation_radius=None, initial_ensemble=None)`
- `gaspari_cohn(distance, cutoff_radius)`

## Running Tests
```powershell
.\.venv311\Scripts\python.exe -m pytest tests/test_assimilation.py -v
```
