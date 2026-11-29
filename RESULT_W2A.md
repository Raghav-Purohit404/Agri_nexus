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
| Tunis Wheat soil evaporation (daily, +/-0.01 mm) | `tests/test_evaporation_reference.py::test_tunis_wheat_initial_daily_evaporation_matches_reference` | XFAIL (strict) | Pre-plant Es begins 3.113 vs 3.073 mm; after the DAP 1 stage reset native Es is 0.458 vs 2.359 mm |
| 100-scenario vectorised performance (< 1 s) | — | NOT RUN (PASS2) | Deferred to PASS 2 |

## 2026-11-29 Engine Diagnosis

- AquaCrop-OSPy 3.1.2 reference run reproduces the fixture; its rainfed yields are shown above. The local golden tests remain strict xfails (yield, SMT70 irrigation, daily CC, soil evaporation); no xfail was removed.
- Corrected the CC comparison to align the golden series beginning 1979-10-01 with crop output beginning 1979-10-15. DAP 13 agrees. The known DAP 13 discrepancy was an alignment artifact; the first CC tolerance failure is DAP 112.
- Added reference tests and equations for HI start/tail, WPy, ET0-dependent water stress thresholds, cold transpiration stress, CO2 water-productivity response, and root depth. NOAA Mauna Loa annual values for 1979-1985 are stored in `tests/golden/noaa_mauna_loa_co2_annual.json` (SHA-256 `20dd8ad0a4996fe6c7e487f613f6edc6274abbaa41bfb8291f677de08e613152`).
- The reference/native daily comparison for 1979-80 shows reference and native CC agree through DAP 55; first difference >0.001 is DAP 56. The reference and native HI agree through DAP 193; first difference >0.001 is DAP 194. With CO2 and cold response enabled, biomass first differs by >0.01 t/ha at DAP 77 and TrPot first differs by >0.01 mm at DAP 101. Native Ks_exp first differs by >0.001 at DAP 4 (0.998675 vs 1.0) and by DAP 8 is 0.795995 vs 1.0. Root depth now matches at DAP 8 (0.314295 m).
- Soil evaporation now uses a spec-digest two-stage REW formulation with subdaily steps and crop-season stage reset. The first seven pre-plant native/reference Es values are [3.113, 2.016, 1.566, 1.601, 1.335, 0.964, 2.567] / [3.073, 1.999, 1.557, 1.595, 1.331, 0.962, 2.583] mm/day. On DAP 1 the native/reference values are 0.458 / 2.359 mm; the mismatch remains a strict xfail pending root-cause diagnosis. The stage reset and two-stage implementation are not golden-validated.
- After the current corrections, measured local rainfed yields are 9.596, 9.018, 9.817, 9.361, 9.408, 9.612 t/ha versus 8.931, 8.395, 9.139, 8.785, 8.718, 8.924. Measured SMT70 irrigation is 78.885, 161.875, 141.934, 192.670, 131.030, 118.074 mm versus 36.01, 85.9, 62.2, 111.0, 50.0, 36.9. Tolerances still fail.
- Both implementations receive the same `ReferenceET` weather column, but a separately saved output-level daily ET0 diff has NOT been run. Full suite after this iteration: 156 passed, 17 skipped, 4 xfailed. Performance, emulator/payoff, and E1-E4 reruns are NOT RUN because W2-A golden behavior remains unresolved.
- Performance targets, emulator/payoff reruns, and E1-E4 reruns are NOT RUN because the golden engine behavior remains unresolved.
