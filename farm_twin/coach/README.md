# Farm Coach

The coach package formats plans and supplied state for farmer-facing screens. It
does not run crop, water, financial, or optimization science. Numeric Today values
are represented as `ValueWithProv` objects with units and provenance.

## Current modules

- `questionnaire`: income-scaled risk questions, situation questions, CRRA
  preference estimate, and CVaR calibration lookup. The checked-in CVaR table has
  no sourced rows, so lookup returns `None` with a visible `PLACEHOLDER` flag.
- `today`: packages service outputs, units, uncertainty, and demo disclosures.
- `i18n`: English and Hindi strings with English/key fallback and display-unit
  conversion helpers.
- `confidence` and `explain`: visible model-state warnings and evidence-only
  explanation formatting.
- `stakeout_pdf`: minimal PDF output for supplied stake-out instructions.
- `consent` and `offline_queue`: injectable adapters; pass a SQLAlchemy session
  to persist consent, user data/tombstones, and retry state in PostGIS. Transport
  and authentication remain caller supplied.
- `contracts`: typed `NotIdentifiedState` for unresolved parameters.

## Run checks

```powershell
.\.venv311\Scripts\python.exe -m pytest tests/test_coach.py tests/test_coach_deep.py -q
.\.venv311\Scripts\python.exe -m ruff check farm_twin/coach/ tests/test_coach.py tests/test_coach_deep.py
```

## Remaining work

The coach is a partial service layer. It needs database-backed consent retention,
validated preference-to-CVaR calibration, fuller per-zone Today cards, and product
integration. Those limitations must remain visible in the UI and status ledger.
