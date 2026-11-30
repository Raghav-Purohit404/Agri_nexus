# Wave 3 Verification Results (`RESULT_W3.md`)

**Date**: 2026-11-30
**Status**: PASS1 (named depth checks run for W3-ASM/CAL/GATE/GP/EMU; no field validation claimed)

| Task | Spec Check | Test Name | Status |
|---|---|---|---|
| W3-HYD | Emitter `q=k*h^x` | `tests/test_hydraulics.py::test_emitter_and_hazen_williams_golden` | PASS |
| W3-HYD | Hazen-Williams 0.73 m | `tests/test_hydraulics.py::test_emitter_and_hazen_williams_golden` | PASS |
| W3-HYD | Pump 0.38 kW & 0.1635 kWh/m3 | `tests/test_hydraulics.py::test_pump_power_and_specific_energy_golden` | PASS |
| W3-HYD | EU/CU, power windows, dual-Kc wetting | `tests/test_hydraulics.py::test_uniformity_and_power_windows_and_partial_wetting` | PASS |
| W3-SHD | Noon shadow 3.5 m Dec / 0.15 m Jun & monotone | `tests/test_shading.py::test_noon_shadow_lengths_jodhpur_and_monotonicity` | PASS |
| W3-SHD | No obstacles = open field & ray-cast oracle <= 1% | `tests/test_shading.py::test_no_obstacles_open_field_and_ray_cast_oracle` | PASS |
| W3-SHD | PV goldens (+-2% GHI/POA, +-3% DC/AC) | `tests/test_golden_pv.py` (9 tests) | PASS |
| W3-SHD | Pmin 3.35 m, agrivoltaic RY/LER, `agrivoltaic_unvalidated` | `tests/test_shading.py::test_agrivoltaics_pmin_ler_and_unvalidated_flag` | PASS |
| W3-ASM | External initial ensemble, inflation, Gaspari-Cohn | `tests/test_assimilation.py::test_enkf_external_initial_ensemble_and_update` | PASS |
| W3-ASM | EnKF vs closed-form scalar Kalman (large N) | `tests/test_assimilation.py::test_enkf_matches_closed_form_kalman_large_n` | PASS |
| W3-ASM | Exact scalar analysis against closed-form gain and seeded perturbations | `tests/test_assimilation.py::test_enkf_scalar_analysis_matches_closed_form_update_exactly` | PASS |
| W3-CAL | Protocol, Multiplier, AbcSmc, HaloBackend fallback | `tests/test_calibration_backends.py::test_calibration_backends_protocol_and_fit` | PASS |
| W3-CAL | Multiplier conjugate `f_hat` exact formula | `tests/test_calibration_backends.py::test_multiplier_conjugate_exact_formula` | PASS |
| W3-CAL | Identifiability rules | `tests/test_calibration_backends.py::test_identifiability_rules` | PASS |
| W3-CAL | Plot n_obs >= 5*n_params and >=20% posterior contraction | `tests/test_calibration_backends.py::test_plot_level_requires_five_observations_per_parameter_and_contraction_below_twenty_percent` | PASS |
| W3-GATE | LOSO, CRPS<=0.95*parent, RMSE+10%, coverage 0.80-0.97 | `tests/test_promotion_gate.py::test_promotion_gate_criteria_and_loso` | PASS |
| W3-GATE | Closed-form Gaussian CRPS check | `tests/test_promotion_gate.py::test_crps_closed_form_zero_error` | PASS |
| W3-GATE | Fair CRPS requires identical seasons and truth values; mismatches rejected | `tests/test_promotion_gate.py::test_gate_fair_crps_uses_identical_season_blocks_and_refuses_mismatch` | PASS |
| W3-GATE | D1 ladder, DriftMonitor rollback, agent block | `tests/test_promotion_gate.py::test_ladder_drift_rollback_and_agent_block` | PASS |
| W3-GP | GP fit/predict and uncertainty growth | `tests/test_soil_kriging.py::test_soil_kriging_gp_fit_predict_and_loo_cv` | PASS |
| W3-GP | LOO RMSE/MAE/coverage matches brute-force refits | `tests/test_soil_kriging.py::test_loo_formula_matches_brute_force_refits` | PASS |
| W3-EMU | In-range emulator, out-of-range simulator fallback | `tests/test_emulator.py::test_fast_twin_conformal_in_range_fallback_and_hash` | PASS |
| W3-EMU | Season-blocked held-out coverage 0.8967; synthetic-reference speedup measured at 6.37x | `tests/test_emulator.py::test_season_blocked_conformal_coverage_085_to_095_and_measured_speedup` | PASS (local timing; synthetic reference only) |
| W4-A | CVaR prototype 2.98/5.379/0.581; lambda=0=EV; EVSI<=EVPI; Ishigami | `tests/test_optimization.py` (4 tests) | PASS |
| — | `mypy` static type check | — | NOT RUN (Windows App Control blocks `.pyd`; no WSL/Docker python image) |
