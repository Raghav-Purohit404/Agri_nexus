# `farm_twin.models.crop`

Water-driven crop simulation (`aquacrop_native`), versioned crop parameter library (`crop_library`), and optional Level-3 external DSSAT cross-check adapter (`dssat_adapter`).

## Public Entry Points
- `get_crop(crop_id, variety=None, hierarchy=None, *, allow_placeholder=False) -> CropParams`
- `list_crops(status=None) -> list[CropParams]`
- `validate(params) -> list[str]`
- `diff(params_a, params_b) -> dict[str, tuple[float | None, float | None]]`
- `run_season(weather, crop_parameters, initial_water, planting_date, ...)`
- `write_inputs(...)`, `parse_summary_out(...)`, `cross_check_yield(...)`

## Example
```python
from farm_twin.models.crop.crop_library import get_crop, list_crops

wheat = get_crop("wheat")
print(wheat.crop_id, wheat.parameters["CCx"], wheat.validated)  # wheat 0.96 False
placeholders = list_crops(status="PLACEHOLDER")  # 12 Indian pilot crops with analog_crop
```

## Running Tests
```powershell
.\.venv311\Scripts\python.exe -m pytest tests/test_crop_library.py -v
```

## Limitations & Warnings
- All crop parameter sets carry `validated=False` until local field trial calibration is supplied.
- The 12 Indian pilot crops (`pearl_millet`, `cluster_bean`, `moth_bean`, `mung_bean`, `mustard`, `chickpea`, `cumin`, `groundnut`, `sesame`, `castor`, `berseem`, `sudan_grass`) are `PLACEHOLDER` entries seeded from `wheat_params.json` with `analog_crop` metadata and wide uncertainty; production use is blocked unless `allow_placeholder=True`.
- DSSAT cross-check (`>25%` disagreement) flags discrepancies and never auto-switches engines.
