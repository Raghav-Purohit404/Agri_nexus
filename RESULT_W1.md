# Wave 1 Acceptance Result: Personalisation & Plant Spacing

- **Wave ID**: WAVE_1
- **Status**: ACCEPTED (W1-A and W1-B DONE)
- **Timestamp**: 2026-11-24T19:57:00+05:30
- **Git Commit Target**: Wave 1 completion

---

## 1. Task Ledger Summary

| Task ID | Title | Status | Coded | Tested | Integrated | Validated | Key Files | Pytest Pass/Fail/Skip |
|---|---|:---:|:---:|:---:|:---:|:---:|---|---|
| **W1-A** | PERSONALISATION: Profile, preferences, constraints, knowledge, zones, hierarchy | DONE | YES | YES | YES | NO | `farm_twin/personalization/*`, `farm_twin/zones/*`, `farm_twin/state/hierarchy.py` | 10/0/0 |
| **W1-B** | SPACING: C1-C14 taxonomy, CropSpacingProfile, points in polygon, CC0, Holliday | DONE | YES | YES | YES | NO | `farm_twin/spacing/*` | 7/0/0 |

---

## 2. Test Verification & Commands Run

- `.\.venv311\Scripts\python.exe -m pytest tests/test_personalization.py tests/test_spacing.py -v`: Exit code 0 (17 passed)
- Full suite verification:
  - `.\.venv311\Scripts\python.exe -m pytest`: Exit code 0
  - **Passed**: 49 tests
  - **Skipped**: 17 tests (HALO benchmarks requiring optional PyTorch/sbi extra)
  - **Failed**: 0 tests
  - **xfailed**: 0 tests
- `.\.venv311\Scripts\python.exe tools/check_halo_docstrings.py`: Exit code 0 (77 stubs checked, 100% compliant)
- `.\.venv311\Scripts\python.exe tools/gen_test_index.py --check`: Exit code 0 (`TEST_INDEX.md` fresh)
- `.\.venv311\Scripts\python.exe -m ruff check farm_twin/personalization/ farm_twin/zones/ farm_twin/spacing/ tests/`: Exit code 0 (All clean)

---

## 3. Wave 1 Invariants & Verification Evidence

- **Zone Area Conservation (Rule R14)**:
  - Enforced tolerance: `0.05 sq ft` (`0.004645152 m²`).
  - Discrepancies exceeding this raise `ZoneAreaConservationError`.
  - Single-zone equivalence verified for whole-plot management.
- **Hierarchy Resolution Precedence**:
  - 5-tier order verified: `ZONE > PLOT > FARM > REGIONAL > GENERIC`.
  - Scalar resolution and dictionary merging verified against test cases.
- **Plant Spacing & Densities (Spec Digest §3.7)**:
  - Rectangular density: $\rho = \frac{10000}{s_r \cdot s_p}\text{ plants/ha}$ verified for Sorghum (148,148), Cotton (49,383), and Potato (83,333).
  - Triangular density: $\rho = \frac{11547}{s^2}\text{ plants/ha}$ verified.
  - Border fraction: $20 \times 40\text{ ft}$ plot with $0.5\text{ m}$ border setback matches worked check $23.3\%$.
  - Stand feasibility: Stand rejected with `InfeasibleStandError` if $< 2$ full rows or $< 4$ plants/row.
  - Holliday economic optimum: $\alpha = 0.5, \beta = 0.01, P = 20, c_{\text{plant}} = 0.4 \implies \rho^* = 450\text{ plants/ha}, Y = 90$ verified.

---

## 4. Deviations from Spec & Resolved Conflicts

- None. All implementations match the specifications in Master Technical Reference, V2 Prompt Series (V2-01, V2-02), and Spec Digest §3.7.

---

## 5. Things NOT Run and Why

- Real field trials for personal profiles or yield-density curves are pending physical field data collection (`validated` stays NO per V2-15).

---

## 6. Open Issues

- None. Wave 1 complete; ready to advance to Wave 2.
