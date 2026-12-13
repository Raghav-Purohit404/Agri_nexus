# HALO readiness seams (HALO internals remain unimplemented)

Updated 2026-12-13 23:32 +05:30. This page records integration seams outside `farm_twin/halo/`; no HALO file was changed.

| Seam | Implemented/tested evidence | Status and limit |
|---|---|---|
| Observation store: value, sigma, modality, time, provenance | `farm_twin.db.repositories.ObservationStore`; `tests/test_edition_halo_seams.py::test_observation_store_returns_value_sigma_modality_time_and_provenance_from_postgis` writes/reads within a transaction against the real PostGIS container. | Tested for one soil-moisture record. Append-only persistence remains in `ObservationRepo`; no zone mapping exists in the current schema, so the store query is plot-scoped. |
| Sentinel pure-pixel / cover-with-sigma hook | `gis.sentinel.plot_stats` + `mixed_pixel_observation_hook`; fixture reports zero pure pixels and sigma 0.125 from a 0.05 base sigma. | Tested for a synthetic 100 m pixel and 64% intersection. This exercises uncertainty plumbing; no satellite scene was downloaded and no agronomic cover validation is claimed. |
| Crop engine parameter draws | `AquaCropOSPyEngine.run_season(..., param_draws=...)`; real pinned wheat fixture test returns one row per draw with draw index and draw-level provenance. | Tested with two explicitly supplied test draws. Outputs remain separate; this is not posterior inference or parameter validation. |
| External EnKF ensemble | Existing `EnsembleKalmanFilter(initial_ensemble=...)`; `tests/test_assimilation.py` exercises external ensemble and exact scalar update. | 3 assimilation tests passed in the item-14 focused command; no HALO import. |
| Resumable prior-range runner | `farm_twin.calibration.prior_range_job.run_prior_range_job`; 10,000 deterministic synthetic callback records, 256-row chunks, atomic checkpoints, restart after 1,024 rows, hash-chain validation and verified idempotent completion. Artifact: `docs/benchmarks/prior_range_orchestration_smoke.json`. | Orchestration seam tested and measured at 0.547436 s for 10k synthetic callback records; 8,000/10,000 (0.80) were inside the explicitly configured emulator-like range [0.1, 0.9]. This is not simulator speed or scientific in-range coverage. |

## Scientific simulator limits

- Reference engine timing from `docs/benchmarks/edition1_performance.json`: 2.0026006 seconds per 243-day bundled wheat season; emulator not used.
- A 10,000-season reference run is **NOT RUN**. Multiplying the measured rate gives an estimate of 20,026 seconds (~5.56 hours), not a measured result. No accepted prior draw bundle or complete ten-year weather fixture was available.
- D1 held-out range flag is false; held-out conformal interval coverage is 0.73421; the emulator remains **NOT PROMOTED**. Its separate measured speed is not proof of scientific adequacy.
- No trained-model in-range coverage or 10,000 real AquaCrop simulator job is claimed.
- `farm_twin/halo/` remains unchanged; HALO inference, priors, neural models, diagnostics, PlotPure algorithms, and experimental design are still stubs.
