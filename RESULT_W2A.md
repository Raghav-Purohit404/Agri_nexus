# Wave 2A Verification Results (`RESULT_W2A.md`)

**Date**: 2026-11-25
**Status**: PASS1 (Engine coded, unit/R14 ledgers PASS, Tunis AquaCrop-OSPy 3.1.2 golden XFAIL — deferred to PASS2)

## Golden & Unit Check Matrix

| Golden / Check | Test Name | Status | Notes |
|---|---|---|---|
| FAO-56 ET0 Uccle ~3.9 mm/day & monotonicity | `tests/test_composed_engine.py::test_fao56_et0_uccle_and_monotonicity` | PASS | Within +/-0.05 mm/day |
| Saxton-Rawls PTF worked values (Sand, Loam, Clay Loam) | `tests/test_w2a_goldens.py::test_ptf_worked_values` | PASS | Matches Spec Digest 3.3 |
| Curve Number CN=75, P=50 -> 16.06 mm | `tests/test_w2a_goldens.py::test_cn75_p50_runoff` | PASS | Exact match |
| GDD Method 1 (26) vs Methods 2 & 3 (22) | `tests/test_w2a_goldens.py::test_gdd_26_vs_22` | PASS | Exact match |
| Salinity (S0, Maas-Hoffman, SAR/ESP, LR 0.111, LF 0.2 -> 7.5 dS/m) | `tests/test_w2a_goldens.py::test_salinity_worked_values_and_steady_state` | PASS | Within tolerance |
| Justes N demand 131 kg/ha & Gypsum 1808 kg/ha | `tests/test_w2a_goldens.py::test_nitrogen_demand_131_and_gypsum_1808` | PASS | Exact match |
| RothC (x=3.644, fractions, rate factors, TSMDmax=-42, C 1e-9, 1-pool, 1000-yr eq) | `tests/test_w2a_goldens.py::test_rothc_worked_values_and_equilibrium` | PASS | Within tolerance |
| Four R14 Mass-Balance Ledgers (Water, Salt, N, C) | `tests/test_w2a_goldens.py::test_four_mass_balance_ledgers_r14` | PASS | All 4 close within R14 bounds |
| Composed Engine determinism, hindcast, MassBalanceError | `tests/test_composed_engine.py::test_composed_engine_determinism_hindcast_and_mass_balance_guard` | PASS | Deterministic |
| Tunis Wheat Rainfed Yields (6 seasons, +/-3%) | `tests/test_tunis_wheat_golden.py::test_tunis_wheat_rainfed_yields` | XFAIL (strict) | Open Issue: `aquacrop_native` 11.20 vs 8.93 t/ha |
| Tunis Wheat SMT 70% Irrigation (6 seasons, +/-5 mm) | `tests/test_tunis_wheat_golden.py::test_tunis_wheat_smt70_irrigation` | XFAIL (strict) | Open Issue: `aquacrop_native` 84.6 vs 36.0 mm |
| Tunis Wheat Daily CC (+/-0.01) | `tests/test_tunis_wheat_golden.py::test_tunis_wheat_daily_cc` | XFAIL (strict) | Open Issue: `aquacrop_native` CC curve divergence |
| 100-scenario vectorised performance (< 1 s) | — | NOT RUN (PASS2) | Deferred to PASS 2 |
