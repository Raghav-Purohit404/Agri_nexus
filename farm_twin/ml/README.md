# Vision and measurement helpers

`counting.py` provides a NumPy Gaussian point-target generator, density-map loss,
and count integrator. No permissive backbone weights or torch training run are
bundled; `PlantCounter.training_status` is `NOT RUN` until an application injects
a trained density predictor.

The package also validates the photo protocol, builds field/date-blocked image
splits, computes count and emergence errors, estimates RGB green fraction with a
binomial standard error, and records trial sample-size designs. Canopy RGB output
is `ESTIMATED` and carries an undismissable unvalidated warning.

## Run checks

```powershell
.\.venv311\Scripts\python.exe -m pytest tests/test_ml.py -q
.\.venv311\Scripts\python.exe -m ruff check farm_twin/ml/ tests/test_ml.py
```
