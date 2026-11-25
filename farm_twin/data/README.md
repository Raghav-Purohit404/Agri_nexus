# `farm_twin.data`

Data provider contracts (`providers/base.py`), weather/soil/market adapters (`providers/`), and soil lab report ingestion (`ingestion/soil_report.py`).

## Public Entry Points
- `OpenMeteoProvider`, `NasaPowerProvider`, `wind_10m_to_2m(u10_ms)`
- `ingest_csv(csv_text, plot_id, lab_name, depth_interval_m, units=None) -> IngestionResult`
- `usda_texture_class(sand_pct, clay_pct) -> str`

## Example
```python
from farm_twin.data.providers.weather_providers import wind_10m_to_2m
from farm_twin.data.ingestion.soil_report import usda_texture_class

print(round(wind_10m_to_2m(3.0), 2))  # 2.24 m/s
print(usda_texture_class(40.0, 20.0))  # loam
```

## Running Tests
```powershell
.\.venv311\Scripts\python.exe -m pytest tests/test_ingestion.py -v
```

## Limitations & Warnings
- Gridded weather (`OpenMeteoProvider`, `NasaPowerProvider`) carries `IMPORTED` provenance and `gridded_reanalysis` flags; never label as `MEASURED`.
- Live provider HTTP verification requires outbound internet; unit tests use mocked HTTP responses and never fabricate data.
