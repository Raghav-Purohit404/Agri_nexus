# `farm_twin.gis`

Geospatial utilities and Sentinel-2 L2A mixed-pixel vegetation extraction (`sentinel.py`).

## Public Entry Points
- `cloud_mask(scl, keep_classes={4, 5, 6})`
- `scale_reflectance(dn, quantification_value=10000, boa_add_offset=None)`
- `indices(b02, b03, b04, b08, b11) -> dict[str, ndarray]` (`ndvi`, `evi`, `ndwi`, `ndmi`, `savi`)
- `plot_stats(values, pixel_geometries, polygon)` — enforces `sub_pixel_plot` flag when `n_pure_pixels == 0`
- `mixed_pixel_observation_hook(stats, base_sigma=0.05)` — HALO PlotPure uncertainty inflation hook
- `fcover_from_ndvi(ndvi)`
- `SoilKrigingGP(length_scale=50.0, ...)` — spatial soil GP/kriging with LOO CV

## Running Tests
```powershell
.\.venv311\Scripts\python.exe -m pytest tests/test_ingestion.py tests/test_soil_kriging.py -v
```

## Limitations & Warnings
- Small plots (< 100 m², e.g., 74 m² Pilot Plot 1) have `n_pure_pixels == 0` on 10 m Sentinel-2 pixels and are always flagged `sub_pixel_plot` with inflated uncertainty.
