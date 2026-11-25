# `farm_twin.models.solar`

Solar PV chain (`pv_engine.py`, `layout_sizing.py`), 3D obstacle shading (`shading.py`), and agrivoltaic strip coupling (`agrivoltaics.py`).

## Public Entry Points
- `shadow_length_m(height_m, solar_elevation_deg)`
- `plot_sunlit_fraction(plot_geom, obstacles, solar_elevation_deg, solar_azimuth_deg)`
- `min_inter_row_pitch_m(width_m, tilt_deg, sun_elev_deg)`
- `agrivoltaic_strip_response(...)` — always carries `quality_flag="agrivoltaic_unvalidated"`

## Running Tests
```powershell
.\.venv311\Scripts\python.exe -m pytest tests/test_golden_pv.py tests/test_shading.py -v
```
