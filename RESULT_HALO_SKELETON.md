# Wave H Acceptance Result: HALO Skeleton + Seams

## 1. Summary of Acceptance Checks

| Check | Requirement | Result | Evidence |
|---|---|:---:|---|
| Import without PyTorch | `import farm_twin.halo` succeeds on Python 3.11 with `HALO_AVAILABLE: False` | PASSED | Zero runtime import of `torch`, `sbi`, `bayesflow`, or `lampe`. Verified in `tests/halo/test_no_torch_import_in_core.py`. |
| Static Linting (Ruff) | `ruff check farm_twin\halo scripts\halo tests\halo` passes with 0 errors | PASSED | All checks passed. Zero unused imports or formatting violations. |
| Strict Type Checking (Mypy) | `mypy farm_twin\halo tests\halo` passes with 0 errors | PASSED | `Success: no issues found in 29 source files` under strict mode. |
| Test Collection (Pytest) | Pytest collects all 17 HALO B1-B8/A1-A8 tests as skipped | PASSED | `20 passed, 17 skipped, 2 xfailed in 2.72s`. Exit code 0. |
| Stub Purity (AST Audit) | Non-data function bodies contain only `NotImplementedError`, `pass`, or `...` | PASSED | Verified across all 22 non-data modules via Python AST walk. |
| Configuration & Seams | Protocols and `HaloConfig` defaults strictly match HALO App. C | PASSED | 4 unit tests passing in `tests/halo/test_types.py`. |

---

## 2. Package File Tree

```
farm_twin/halo/
├── __init__.py                  (lazy exports, __version__, HALO_AVAILABLE flag)
├── config.py                    (FULL: HaloConfig with App C defaults)
├── context.py                   (stub: sample_context, sample_weather_scenario, build_context_vector)
├── design.py                    (stub: compute_eig_bound, compute_evsi, rank_measurements_greedy, detect_identifiability_alerts)
├── diagnostics.py               (stub: compute_sbc_ranks, compute_tarp_coverage, compute_c2st, compute_amortisation_gap)
├── discrepancy.py               (stub: sample_discrepancy, apply_discrepancy, TypicalityGate, ConformalWrapper, CrossSimulatorAudit)
├── encoder.py                   (stub: MAB, ISAB, PMA, ContextEncoderFiLM, WeatherEncoderPerceiver, SetEncoder)
├── flows.py                     (stub: PosteriorHead protocol, SplineFlowHead, FlowMatchingHead)
├── hierarchy.py                 (stub: GlobalHead, hierarchical_pooling, compute_multilevel_loss, compute_partial_pooling_shrinkage)
├── infer.py                     (stub: run_inference Algorithm 2, assemble_posterior_result)
├── interfaces.py                (FULL: SimulatorProtocol, EmulatorProtocol, ObservationStoreProtocol, ParameterSetRegistryProtocol, PromotionGateProtocol, PlannerUtilityProtocol, MeasurementRanker, CalibrationBackend)
├── obs_process.py               (stub: sample_observation_schedule, simulate_observation_noise, simulate_observation_set)
├── poc_baseline.py              (stub: run_poc_baseline, evaluate_observation_sets, calibrate_cqr_poc)
├── prior.py                     (stub: transform_to_unconstrained, transform_to_constrained, sample_hyperprior, sample_hierarchy, compute_prior_hash)
├── registry.py                  (stub: package_halo_artifact, handoff_to_promotion_gate)
├── tokenizer.py                 (stub: sinusoidal_positional_encoding, encode_single_token, tokenize_observation_set, mask_observations)
├── train.py                     (stub: TrainingCurriculum P0-P5, train_phase, evaluate_sbc_early_stopping, run_training_pipeline)
├── types.py                     (FULL: Modality, ObservationTuple, ObservationSet, ParameterSpec, CalibrationMeta, PosteriorResult, MeasurementCandidate, RankedMeasurement)
├── IMPLEMENTATION_CHECKLIST.md  (complete checklist of every stub function)
├── README_HALO.md               (milestones M0-M7, dependency graph, file reference map)
├── plotpure/
│   ├── __init__.py
│   ├── baseline_naive.py        (stub: compute_naive_fcover, verify_figure_1_check)
│   ├── geometry.py              (stub: gaussian_psf_kernel, rasterize_plot_mask, compute_pixel_overlap_weights)
│   ├── operator.py              (stub: compute_vegetation_indices, estimate_pure_plot_cover)
│   ├── synth_mixtures.py        (stub: sample_random_plot_geometry, mix_spectral_pixels)
│   ├── temporal_prior.py        (stub: CropTrajectoryVAE, sample_prior_trajectory)
│   └── unmixing.py              (stub: PlotPureUnmixingNetwork, compute_unmixing_loss)
└── sim/
    ├── aquacrop_wrapper.py      (stub: run_aquacrop_season, run_aquacrop_batch, get_simulator_hash)
    └── external_audit.py        (stub: run_wofost_subprocess, run_dssat_container, parse_external_simulation_output)

scripts/halo/
├── gen_audit_sets.py            (argparse CLI for cross-simulator benchmarks)
├── gen_tuples_fasttwin.py       (argparse CLI for 1e6 FastTwin synthetic tuples)
├── gen_tuples_true_sim.py       (argparse CLI for 1e5 AquaCrop tuples with discrepancy)
├── run_c2st_vs_mcmc.py          (argparse CLI for C2ST MCMC comparison)
└── run_sbc.py                   (argparse CLI for Simulation-Based Calibration evaluation)

tests/halo/
├── test_benchmarks.py           (B1-B8 benchmark stubs and A1-A8 ablation stubs)
├── test_encoder.py              (SetEncoder permutation invariance test stub)
├── test_no_torch_import_in_core.py (Rule D2 test: zero unconditional torch imports)
└── test_types.py                (Full test suite for types, config defaults, protocols)
```
