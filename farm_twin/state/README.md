# State & Composed Engine Package (`farm_twin.state`)

Orchestrates daily deterministic simulation across coupled physical and biological modules (`reference_et`, `soil_water`, `salinity`, `nutrients`, `rothc`), enforces Rule R14 mass-balance closure, and resolves 5-level parameter hierarchies (`GENERIC -> REGIONAL -> FARM -> PLOT -> ZONE`).

## Public Entry Points

- `FarmStateEngine`: Deterministic step/run/hindcast/what_if orchestrator with `MassBalanceError` enforcement.
- `build_composed_engine()`: Constructs the composed daily `FarmStateEngine` wiring ET0, soil water, salinity, nutrients, and RothC.
- `topological_order(edges, active_models)` & `negotiate(...)`: Coupling graph sorting with 1-day lag cycle breaking.
- `resolve_hierarchy_value(...)` & `merge_hierarchy_dicts(...)`: 5-tier parameter precedence (`ZONE > PLOT > FARM > REGIONAL > GENERIC`).

## Minimal Runnable Example

```python
from farm_twin.state.engine import DailyForcing, build_composed_engine

engine = build_composed_engine()
state = {"lat_deg": 26.2389, "elev_m": 224.0, "water_mm": 120.0, "salt_kg_ha": 300.0, "no3_kg_ha": 40.0, "soc_tC_ha": 16.7}
forcings = [DailyForcing(date="2026-01-01", weather={"tmax_c": 25.0, "tmin_c": 10.0, "rain_mm": 0.0, "rh_mean_pct": 45.0, "u2_ms": 2.0})]
result = engine.run_one(state, forcings, seed=42)
```

## How to Run Tests

```powershell
.\.venv311\Scripts\python.exe -m pytest tests/test_composed_engine.py -v
```

## Known Limitations & Warnings

- Tunis wheat seasonal regression targets (`tests/golden/aquacrop_tunis_wheat.json`) require `tunis_climate.txt` from optional `AquaCrop-OSPy`; `aquacrop_native` is currently marked `IMPLEMENTED_NOT_GOLDEN_VALIDATED`.
- Salinity and nutrient modules carry `unvalidated_locally` / prior-constant flags until field calibration data is supplied.
