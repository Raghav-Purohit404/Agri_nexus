# Reproducible experiments and pilot protocol

This package contains hash-pinned E1-E4 reproduction scripts and the W6-C
pre-registration/pilot evaluation harness. Pilot predictions are frozen at
creation and their SHA-256 covers plot/zone/variable/date/season, prediction
interval, model version, and parameter-set id.

`skill_report` compares against each supplied baseline, computes fair ensemble
CRPS and empirical PIT when ensemble samples are provided, and reports interval
coverage. Missing ensemble information remains `None`. `evaluate_pilot` checks
the preregistered thresholds. `mark_validated` records an evidence link but keeps
`validated=false` for agronomist review.

## Run checks

```powershell
.\.venv311\Scripts\python.exe -m pytest tests/test_pilot_protocol.py -q
.\.venv311\Scripts\python.exe -m ruff check experiments/pilot_protocol.py tests/test_pilot_protocol.py
```
