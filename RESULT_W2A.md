# Wave 2A Verification Results (`RESULT_W2A.md`)

**Date**: 2026-11-29
**Status**: PASS1 (engine kernels coded; Tunis AquaCrop-OSPy 3.1.2 golden remains XFAIL)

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
| Tunis Wheat Rainfed Yields (6 seasons, +/-3%) | `tests/test_tunis_wheat_golden.py::test_tunis_wheat_rainfed_yields` | XFAIL (strict) | Forced run currently fails first season: 11.274 vs 8.931 t/ha (+/-3% fails); all six measured in reference are 8.931, 8.395, 9.139, 8.785, 8.718, 8.924 t/ha |
| Tunis Wheat SMT 70% Irrigation (6 seasons, +/-5 mm) | `tests/test_tunis_wheat_golden.py::test_tunis_wheat_smt70_irrigation` | XFAIL (strict) | Forced run currently fails first season: 86.153 vs 36.01 mm (+/-5 mm fails) |
| Tunis Wheat Daily CC (+/-0.01) | `tests/test_tunis_wheat_golden.py::test_tunis_wheat_daily_cc` | XFAIL (strict) | Calendar alignment corrected: DAP 13 matches 0.0675; first tolerance failure is DAP 112: 0.93333 vs 0.92328 |
| 100-scenario vectorised performance (< 1 s) | — | NOT RUN (PASS2) | Deferred to PASS 2 |

## 2026-11-29 Engine Diagnosis

- AquaCrop-OSPy 3.1.2 reference run reproduces the fixture; its rainfed yields are shown above. The local golden tests were run with `--runxfail` and produce three failures (yield, SMT70 irrigation, daily CC); no xfail was removed.
- Corrected the CC comparison to align the golden series beginning 1979-10-01 with crop output beginning 1979-10-15. DAP 13 agrees. The known DAP 13 discrepancy was an alignment artifact; the first CC tolerance failure is DAP 112.
- Added `tests/test_crop_hi_reference.py` for zero HI through HIstart, grain HI linear tail, and WPy adjustment. Implemented those reference equations in the HI/biomass kernel. The three focused tests pass. This did not resolve the golden yield gap.
- ET0 is supplied from the same `ReferenceET` forcing column; a separate saved daily ET0 diff has NOT been run. Daily Ks and biomass time series have NOT been fully diffed against reference output. These are the next diagnosis steps before changing water-balance behavior.
- Performance targets, emulator/payoff reruns, and E1-E4 reruns are NOT RUN because the golden engine behavior remains unresolved.
