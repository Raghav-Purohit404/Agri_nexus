# `farm_twin.emulator`

FastTwin GBDT surrogate (`fast_twin.py`) with Latin Hypercube Sampling (`latin_hypercube_sample`), season-blocked split-conformal prediction intervals, strict `in_range()` outlier guard with full-simulator fallback, and deterministic `version_hash`.

## Running Tests
```powershell
.\.venv311\Scripts\python.exe -m pytest -p no:langsmith tests/test_emulator.py -v
```
