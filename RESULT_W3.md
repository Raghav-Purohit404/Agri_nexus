# Wave 3 Verification Results (`RESULT_W3.md`)

**Date**: 2026-11-27
**Status**: PASS1 (All W3-HYD..W3-GP spec checks verified; W3-EMU pending next)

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
| W3-CAL | Protocol, Multiplier, AbcSmc, HaloBackend fallback | `tests/test_calibration_backends.py::test_calibration_backends_protocol_and_fit` | PASS |
| W3-CAL | Multiplier conjugate `f_hat` exact formula | `tests/test_calibration_backends.py::test_multiplier_conjugate_exact_formula` | PASS |
| W3-CAL | Identifiability rules | `tests/test_calibration_backends.py::test_identifiability_rules` | PASS |
| W3-GATE | LOSO, CRPS<=0.95*parent, RMSE+10%, coverage 0.80-0.97 | `tests/test_promotion_gate.py::test_promotion_gate_criteria_and_loso` | PASS |
| W3-GATE | Closed-form Gaussian CRPS check | `tests/test_promotion_gate.py::test_crps_closed_form_zero_error` | PASS |
| W3-GATE | D1 ladder, DriftMonitor rollback, agent block | `tests/test_promotion_gate.py::test_ladder_drift_rollback_and_agent_block` | PASS |
| W3-GP | GP fit/predict, uncertainty growth, closed-form LOO-CV | `tests/test_soil_kriging.py::test_soil_kriging_gp_fit_predict_and_loo_cv` | PASS |
| — | `mypy` static type check | — | NOT RUN (Windows App Control blocks `.pyd`; no WSL/Docker python image) |
