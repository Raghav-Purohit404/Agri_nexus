# HALO: Hierarchical Amortized Local Optimization

HALO is the simulation-based inference (SBI) and sequential experimental design engine of the Farm Digital Twin. It performs fast, amortized Bayesian parameter calibration ($\le 10$ ms CPU/zone) from sparse, multi-modal, asynchronous field observations, and guides cost-effective soil and crop measurements through sequential experimental design (HALO-D).

> **Note for Developers**:
> This package is structured as a complete, typed skeleton. All domain models, configuration defaults, and Protocol seams are fully functional. All internal inference, training, attention, and neural network algorithms are stubs raising `NotImplementedError` with self-contained mathematical docstrings, numbered algorithm steps, and exact equations. You do not need to open external PDFs to implement any stub.

---

## 1. Milestone Roadmap and Suggested Implementation Order

```mermaid
flowchart TD
    M0["M0: Priors, Context & Simulation Wrapper<br/>(prior.py, context.py, obs_process.py, sim/aquacrop_wrapper.py)"] --> M1["M1: PoC Baseline & Diagnostics<br/>(poc_baseline.py, diagnostics.py)"]
    M1 --> M2["M2: Tokenizer, Set Encoder & Flow Heads<br/>(tokenizer.py, encoder.py, flows.py, train.py)"]
    M2 --> M3["M3: Hierarchical Multi-Level Inference<br/>(hierarchy.py)"]
    M3 --> M4["M4: Structural Discrepancy & Robustness<br/>(discrepancy.py, sim/external_audit.py)"]
    M4 --> M5["M5: Sequential Experimental Design<br/>(design.py)"]
    M4 --> M6["M6: PlotPure Sub-Pixel Operator<br/>(plotpure/*)"]
    M5 --> M7["M7: Online Runtime Inference & Registry<br/>(infer.py, registry.py)"]
    M6 --> M7
```

| Milestone | Modules | Primary Spec Sections | Key Focus |
|---|---|---|---|
| **M0** | `types.py`, `config.py`, `interfaces.py`, `prior.py`, `context.py`, `obs_process.py`, `sim/aquacrop_wrapper.py` | HALO 5.1; Master Ref 2, 3, 15 | Prior distributions, observation simulator, AquaCrop deterministic runner. |
| **M1** | `poc_baseline.py`, `diagnostics.py` | HALO 5.7, 6; App. F | PoC reproduction, SBC rank uniformity, TARP, C2ST metrics. |
| **M2** | `tokenizer.py`, `encoder.py`, `flows.py`, `train.py` | HALO 5.2, 5.3; App. B (Alg 1) | SetEncoder (ISAB x4, PMA, FiLM, Perceiver), Spline/FM heads, dropout masking. |
| **M3** | `hierarchy.py` | HALO 5.3 (Eq. E5.7); Master Ref 15.3 | GlobalHead hyperposterior, multi-level loss, partial-pooling shrinkage. |
| **M4** | `discrepancy.py`, `sim/external_audit.py` | HALO 5.4 (Eq. E5.8, E5.16) | Discrepancy prior $\Delta$, TypicalityGate, CQR conformal wrapper, out-of-process audits. |
| **M5** | `design.py` | HALO 5.5 (Eq. E5.9–E5.12); App. B (Alg 3) | HALO-D: EIG lower bound, EVSI, greedy ranking, identifiability alerts. |
| **M6** | `plotpure/*` | HALO 5.6 (Eq. E5.13, E5.14) | Sub-pixel unmixing for 55–125 m² plots convolved with 10-m Sentinel-2 PSF. |
| **M7** | `infer.py`, `registry.py` | HALO 5.8; App. B (Alg 2) | Runtime calibration ($\le 10$ ms), artifact packaging, Promotion Gate handoff. |

---

## 2. Prerequisites: What Must Exist Elsewhere in the Repository

Before running the full HALO training pipeline, the following core repository components must be populated:
1. **Pinned Simulator**: `AquaCrop-OSPy 3.1.2` (@ `a1a616f`) must be runnable via `farm_twin/halo/sim/aquacrop_wrapper.py`.
2. **Weather Time Series**: Multi-year weather forcing (daily Tmax, Tmin, Precip, Solar, RH, Wind) in `farm_twin/data/providers/`.
3. **Surrogate Model (FastTwin)**: Trained FastTwin emulator in `farm_twin/emulator/fast_twin.py` implementing `EmulatorProtocol` with `.in_range()` guard.
4. **Observation Store**: `ObservationStoreProtocol` implemented in `farm_twin/db/repositories.py` providing zone observations.
5. **Promotion Gate**: `PromotionGateProtocol` in `farm_twin/calibration/promotion_gate.py` providing baseline ladder evaluation.
6. **Planner Utility**: Decision utility function in `farm_twin/optimization/milp_cvar.py` or `farm_twin/personalization/profile.py`.

---

## 3. "What You Need to Read" File Reference Table

| HALO File | HALO Spec Section | Blueprint / V2 / Farm Brain Section | Other Repo Files Read / Written |
|---|---|---|---|
| `types.py` | 5.1, 5.8 | Master Ref 3 (Domain entities, Provenance) | Read by all `halo.*` modules |
| `config.py` | App. C | Master Ref 2.6 | Read by all `halo.*` modules |
| `interfaces.py` | 4.1, 4.2 | Master Ref 2.4, 15.5; V2-08 | `calibration/backends.py`, `emulator/fast_twin.py` |
| `prior.py` | 5.1, Eq. E2.1 | Master Ref 15.3 (Eq. E15.1–E15.3) | `state/hierarchy.py` |
| `context.py` | 5.1 | Master Ref 5.1, 6.1 | `data/providers/weather_providers.py`, `models/soil/pedotransfer.py` |
| `obs_process.py` | 5.1, 6.2 | Build-Your-Own Section 8 | `gis/sentinel.py`, `halo/types.py` |
| `tokenizer.py` | 5.2 (E5.1), 5.3 (E5.6) | V2-01, V2-05 | `halo/types.py`, `halo/encoder.py` |
| `encoder.py` | 5.2 (E5.2) | Master Ref 2.1 | `halo/tokenizer.py`, `halo/flows.py` |
| `flows.py` | 5.2 (E5.3, E5.5) | Build-Your-Own Section 6.3 | `halo/encoder.py`, `halo/train.py` |
| `hierarchy.py` | 5.3 (E5.7) | Master Ref 15.3 | `state/hierarchy.py`, `halo/flows.py` |
| `discrepancy.py` | 5.4 (E5.8, E5.16) | Build-Your-Own 4.1 (E1), App. D | `calibration/promotion_gate.py` |
| `train.py` | 5.3, App. B (Alg 1) | Master Ref 15.4; V2-14 | `halo/encoder.py`, `halo/flows.py`, `halo/diagnostics.py` |
| `infer.py` | 5.8, App. B (Alg 2) | Master Ref 15.5; V2-08 | `calibration/backends.py`, `api/service.py` |
| `diagnostics.py` | 5.7 (E5.15), 8 | Master Ref 1.3, 15.5 | `halo/train.py`, `experiments/pilot_protocol.py` |
| `design.py` | 5.5 (E5.9–E5.12), Alg 3 | Master Ref 14, 16.3; V2-09 | `voi/value_of_information.py`, `coach/service.py` |
| `poc_baseline.py` | 6.1, 6.2; App. F (F1) | Build-Your-Own 4.2 (E2) | `experiments/reproduce_halo_poc_inputs.py` |
| `registry.py` | 5.8 | Master Ref 2.6 | `mlops/registry.py`, `calibration/promotion_gate.py` |
| `sim/aquacrop_wrapper.py` | 5.1, 6.1 | Master Ref 7 | `models/crop/aquacrop_native.py` |
| `sim/external_audit.py` | 5.4 | Master Ref 2.5, 7.3 | External DSSAT / WOFOST CLI |
| `plotpure/geometry.py` | 5.6 (E5.13) | Master Ref 4.1, 4.3 | `gis/plot_geometry.py`, `gis/sentinel.py` |
| `plotpure/synth_mixtures.py`| 5.6 | Master Ref 4.3 | `plotpure/geometry.py`, `plotpure/unmixing.py` |
| `plotpure/temporal_prior.py`| 5.6 | Build-Your-Own Section 8 | `plotpure/unmixing.py` |
| `plotpure/unmixing.py` | 5.6 (E5.14) | Master Ref 4.3 | `plotpure/operator.py` |
| `plotpure/operator.py` | 5.6 | Master Ref 4.3; V2-05 | `gis/sentinel.py`, `assimilation/enkf.py` |
| `plotpure/baseline_naive.py`| 1 (Fig 1), 8 (A8) | Master Ref 4.3 | `tests/halo/test_benchmarks.py` |
