# `farm_twin.calibration`

Calibration backends (`backends.py`: `MultiplierBackend`, `AbcSmcBackend`, `HaloBackend` fallback), hierarchical Bayesian utilities (`bayes.py`, `hierarchy.py`), and the independent promotion gate (`promotion_gate.py`).

## Public Entry Points
- `MultiplierBackend.fit(obs_sets, priors, hierarchy) -> PosteriorResult`
- `AbcSmcBackend.fit(obs_sets, priors, hierarchy) -> PosteriorResult`
- `HaloBackend(fallback=MultiplierBackend()).fit(...)`
- `check_identifiability(obs_sets, param_names) -> IdentifiabilityReport`

## Running Tests
```powershell
.\.venv311\Scripts\python.exe -m pytest tests/test_calibration_backends.py -v
```
