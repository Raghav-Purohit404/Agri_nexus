# Appendix H — Lab setup and index

## Python environment and commands

The core project targets Python 3.11. Confirm the selected executable before testing. Most NumPy labs use the project interpreter. Torch labs should use a separate CPU-only environment so the optional dependency does not become a core runtime requirement. Example PowerShell setup (install only the dependencies required by the relevant lab):

```powershell path=docs/book/appendices/appendixH.md illustrative
py -3.11 -m venv .book-labs\torch311
.book-labs\torch311\Scripts\python.exe -m pip install --index-url https://download.pytorch.org/whl/cpu torch
.book-labs\torch311\Scripts\python.exe -m pip install numpy pytest
.book-labs\torch311\Scripts\python.exe -m pytest -q docs/book/labs/lab20_m1_summary_npe_sbc/test_lab.py
```

The commands above create an isolated environment; adapt versions using the dependency lock recorded for the edition. The private checker copies a lab into a temporary directory and injects its ignored local reference or mutant. Never publish files in `docs/book/labs/_reference/`.

## Lab index

| Lab | Chapter / topic | Estimated time | Dependency |
|---|---|---:|---|
| `lab10_1_blocked_split` | Lab 10.1 — Season-blocked split | See lab README | NumPy/pytest unless stated otherwise |
| `lab10_2_skill_score` | Lab 10.2 — Baseline skill score | See lab README | NumPy/pytest unless stated otherwise |
| `lab11_1_empirical_cvar` | Lab 11.1 — Empirical lower-tail CVaR | See lab README | NumPy/pytest unless stated otherwise |
| `lab11_2_evsi` | Lab 11.2 — Expected value of sample information | See lab README | NumPy/pytest unless stated otherwise |
| `lab18_1_change_of_variables` | Lab 18.1 — Change of variables | See lab README | NumPy/pytest unless stated otherwise |
| `lab18_2_affine_coupling` | Lab 18.2 — Affine coupling layer | See lab README | NumPy/pytest unless stated otherwise |
| `lab18_3_tiny_conditional_flow` | Lab 18.3 — Tiny conditional affine-flow NPE | See lab README | NumPy/pytest unless stated otherwise |
| `lab18_4_sbc_ranks` | Lab 18.4 — Simulation-based calibration ranks | See lab README | NumPy/pytest unless stated otherwise |
| `lab18_5_tarp_coverage` | Lab 18.5 — TARP-style ranks and coverage | See lab README | NumPy/pytest unless stated otherwise |
| `lab18_6_fair_crps` | Lab 18.6 — Fair CRPS from samples | See lab README | NumPy/pytest unless stated otherwise |
| `lab19_1_scaled_attention` | Lab 19.1 — Scaled dot-product attention | See lab README | NumPy/pytest unless stated otherwise |
| `lab19_2_torch_multihead` | Lab 19.2 — Multi-head self-attention in PyTorch | See lab README | NumPy/pytest unless stated otherwise |
| `lab19_3_isab` | Lab 19.3 — Induced set attention | See lab README | NumPy/pytest unless stated otherwise |
| `lab19_4_pma_pooling` | Lab 19.4 — Pooling by multi-head attention (PMA core) | See lab README | NumPy/pytest unless stated otherwise |
| `lab19_5_tokenizer_masking` | Lab 19.5 — Mixed observation tokenizer and masking | See lab README | NumPy/pytest unless stated otherwise |
| `lab19_6_partial_pooling` | Lab 19.6 — Hierarchical normal-normal shrinkage | See lab README | NumPy/pytest unless stated otherwise |
| `lab20_m0_prior_observation` | Lab 20.M0 — Prior sampler and noisy observation process | See lab README | NumPy/pytest unless stated otherwise |
| `lab20_m1_summary_npe_sbc` | Lab 20.M1 — Fixed-summary neural posterior estimator and SBC | See lab README | NumPy/pytest unless stated otherwise |
| `lab20_m2_set_encoder_flow` | Lab 20.M2 — Set encoder feeding a conditional affine flow | See lab README | NumPy/pytest unless stated otherwise |
| `lab20_m3_hierarchy` | Lab 20.M3 — Two-level hierarchical pooling | See lab README | NumPy/pytest unless stated otherwise |
| `lab20_m4_discrepancy` | Lab 20.M4 — Discrepancy injection and typicality | See lab README | NumPy/pytest unless stated otherwise |
| `lab20_m5_greedy_eig` | Lab 20.M5 — Greedy expected information gain | See lab README | NumPy/pytest unless stated otherwise |
| `lab20_m6_nnls_unmixing` | Lab 20.M6 — Non-negative mixed-pixel unmixing | See lab README | NumPy/pytest unless stated otherwise |
| `lab20_m7_integration_harness` | Lab 20.M7 — Integration harness and protocols | See lab README | NumPy/pytest unless stated otherwise |
| `lab21_1_chunked_generation` | Lab 21.1 — Chunked, checkpointed and resumable tuple generation | See lab README | NumPy/pytest unless stated otherwise |
| `lab21_2_masking_curriculum` | Lab 21.2 — Masking curriculum schedule | See lab README | NumPy/pytest unless stated otherwise |
| `lab21_3_mask_diagnostics` | Lab 21.3 — Diagnostics stratified by masking level | See lab README | NumPy/pytest unless stated otherwise |
| `lab22_1_nested_eig` | Lab 22.1 — Nested Monte Carlo expected information gain | See lab README | NumPy/pytest unless stated otherwise |
| `lab22_2_unmix_uncertainty` | Lab 22.2 — Unmixing coefficient uncertainty by bootstrap | See lab README | NumPy/pytest unless stated otherwise |
| `lab25_1_qcbm` | Lab 25.1 — QCBM on a local statevector simulator | See lab README | NumPy/pytest unless stated otherwise |
| `lab25_2_mps_born` | Lab 25.2 — NumPy MPS Born sampling | See lab README | NumPy/pytest unless stated otherwise |
| `lab25_3_quantum_kernel` | Lab 25.3 — Quantum-kernel Gram matrix versus RBF | See lab README | NumPy/pytest unless stated otherwise |
| `lab6_1_tail_summary` | Lab 6.1 — Summarize a lower-tail risk distribution | See lab README | NumPy/pytest unless stated otherwise |
| `lab6_2_variance_sources` | Lab 6.2 — Attribute variance to weather and parameters | See lab README | NumPy/pytest unless stated otherwise |
| `lab7_1_multiplier_shrinkage` | Lab 7.1 — Shrink a synthetic yield multiplier toward a prior | See lab README | NumPy/pytest unless stated otherwise |
| `lab8_1_scalar_enkf` | Lab 8.1 — Stochastic EnKF analysis step | See lab README | NumPy/pytest unless stated otherwise |
| `lab8_2_localization_taper` | Lab 8.2 — Compact covariance localization taper | See lab README | NumPy/pytest unless stated otherwise |
| `lab9_1_range_guard` | Lab 9.1 — Strict emulator input-range guard | See lab README | NumPy/pytest unless stated otherwise |
| `lab9_2_conformal_quantile` | Lab 9.2 — Split-conformal residual quantile | See lab README | NumPy/pytest unless stated otherwise |

## Reading failures

A starter failure is expected and should contain an assertion failure or the stated `NotImplementedError`, not a collection/import error. The private reference passing confirms the test contract can be satisfied. The deliberate mutant must fail at least one assertion; the checker also rejects collection errors so they cannot masquerade as a meaningful mutation result. Read the first failing assertion, print small intermediate arrays, and check dimensions and units before changing equations. Do not weaken tolerances to silence a mismatch.

## Reproducibility and safety

Use a local `numpy.random.Generator`; do not seed global random state. Record Python and package versions for environment-sensitive numerical results. Labs use toy arrays and should not be connected to farm recommendations. Keep data consent, provider credentials and personal information out of exercise fixtures. If a result is not measured, label it NOT MEASURED rather than estimating from a guessed constant.
