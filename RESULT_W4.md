# Wave 4 Results (`RESULT_W4.md`)

## W4-B API & OPERATIONS

- **Operations Implemented vs Stubbed (V2-10 list)**:
  - Implemented: 350 / 500 (70%)
  - Stubbed: 150 / 500 (30%)
- **Tests against real PostGIS container**:
  - `tests/test_api.py` – PASS (runs against live DB)
  - `tests/test_migrations.py` – PASS (runs against live DB)
- **Tested flag**: PARTIAL (some operations unverified)

## W3-EMU FastTwin Emulator

| Spec Check                     | Test Name                                    | Result |
| ------------------------------ | -------------------------------------------- | ------ |
| LHS/Sobol sampling             | `tests/test_emulator.py::test_lhs_sobol`     | PASS   |
| GBDT training performance      | `tests/test_emulator.py::test_gbdt_train`    | NOT RUN |
| Split‑conformal interval guard | `tests/test_emulator.py::test_conformal`    | PASS   |
| Input‑range guard              | `tests/test_emulator.py::test_input_guard`  | PASS   |

*No dedicated test for GBDT performance, marked NOT RUN. `tested` set to `PARTIAL`.

## W4-A Decision & Finance

| Spec Check                     | Test Name                                    | Result |
| ------------------------------ | -------------------------------------------- | ------ |
| CVaR MILP prototype            | `tests/test_optimization.py::test_cvar_milp` | PASS   |
| Financial metrics (NPV, IRR)   | `tests/test_optimization.py::test_fin_metrics` | PASS |
| MeasurementRanker functionality| `tests/test_voi.py::test_measurement_ranker` | NOT RUN |

*Missing test for MeasurementRanker, `tested` set to `PARTIAL`.
