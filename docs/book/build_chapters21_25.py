"""Write source-grounded Vol 2 chapters 21–25 and five generic coding labs."""
from __future__ import annotations

from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
CH=ROOT/"docs/book/chapters"
LABS=ROOT/"docs/book/labs"
PRIV=LABS/"_reference"

CHAPTERS={
"21_training_pipeline.md": r'''# 21 — Training pipeline and compute

## What you will learn

This chapter follows simulated evidence from prior draws through a training tuple, a neural objective, masking and evaluation. It explains the simulator/emulator distinction, the meaning of an in-range guard, checkpointed chunk generation, training losses, optimizer schedules, and diagnostics at multiple missingness levels. The project’s real compute measurements are separated from estimates, and no unmeasured HALO workload is reported as completed.

## Prerequisites

Read Chapters 18–20. You should understand data loaders, stochastic optimization, conditional density losses, set masks, basic hashing, and season-blocked validation. A training row is not automatically an independent observation: multiple synthetic scenarios can share a weather year, parameter draw, simulator version, or data-generating block.

## Labs in this chapter

Three labs cover resumable chunk generation, a masking curriculum schedule, and diagnostics stratified by mask rate. The tasks use deterministic toy callbacks and NumPy arrays. Their tests check engineering contracts, not HALO training or farm validity.

## Chapter in brief

A training pipeline is a reproducible experiment, not a loop around an optimizer. Each tuple must retain its parameter draw, context, forcing identity, observation mask, simulator identity and provenance. If an emulator generates tuples, its in-range support guard and promotion status are part of the evidence; extrapolated emulator output must not silently replace the reference simulator. A masking curriculum changes the training distribution and therefore must be evaluated at each relevant missingness regime. Training loss is only one diagnostic. Calibration, posterior predictive checks, predictive scores, subgroup behavior and independent season blocks all matter. Compute planning must use measured simulator throughput and report when a proposed run was not executed.

## From a prior draw to a training tuple

Let a prior draw be $\theta_i$, contextual covariates be $c_i$, and a season-preserving weather path be $w_i$. A scientific simulator produces a latent trajectory $x_i=F(\theta_i,c_i,w_i;v)$, where $v$ identifies the simulator version and input bundle. An observation operator samples times and modalities and adds a measurement process, yielding $y_i=G(x_i,\eta_i; m_i)$ with error variables $\eta_i$ and mask $m_i$. A training record should be able to reconstruct every term that contributed to the pair $(y_i,\theta_i)$.

This tuple has more metadata than a pair of arrays. It includes input hashes, parameter and prior versions, weather record identifiers, random seeds or seed derivation, crop-engine identity, observation schedule, units, provenance and schema version. A model trained on tuples without this lineage cannot be reproducibly calibrated when a future observation arrives. Failures must remain in the log with an error classification; dropping simulator failures can induce selection bias when failure probability depends on parameter values.

## Simulator and emulator in the loop

The reference simulator is the scientific implementation against which the intended process is defined. An emulator approximates simulator outputs and can reduce the cost of generating large training sets. It does not become the reference merely because it is faster. Its prediction domain must be represented by a versioned support guard, and predictions outside that domain must use the documented reference fallback or return an explicit unsupported status.

Training on an emulator can create a second approximation layer: posterior error reflects both density estimation and emulator error. A valid comparison uses paired inputs, includes reference simulator evaluations on held-out parameter/context regions, and evaluates errors that matter for the posterior and decision. If the emulator has not passed the project's season-blocked promotion gate, it remains NOT PROMOTED. A fast neural posterior trained on an untrusted emulator is not a shortcut to scientific validation.

## Chunking, checkpoints, and hashes

Large tuple jobs should be divided into deterministic chunks. Each chunk records its index, input manifest hash, random-state derivation, simulator version, row count, output content hash and status. A checkpoint should be committed atomically only after output rows and their manifest agree. On resume, the runner verifies prior chunk hashes before continuing; it does not skip corrupted data or rerun a different parameter draw under the same row identifier.

Content hashes establish byte identity, not correctness. A hash of a mislabeled result remains a hash of a mislabeled result. Retain readable provenance alongside hashes and use deterministic serialization. Distinguish a code commit, an input data hash, a simulator identity and an artifact hash. Include failures and incomplete chunks in the job summary so that the denominator of the generated dataset is visible.

## Objectives and optimization

For neural posterior estimation, a common objective is empirical negative log density, $\mathcal L_{NPE}=-N^{-1}\sum_i \log q_\phi(\theta_i|y_i,c_i)$. This is a proper density objective when tuples follow the target joint distribution and the density is normalized. It does not directly guarantee conditional calibration for every mask pattern, crop or region. Flow-matching heads have different training objectives and solver costs; report the exact objective selected by the implementation rather than referring generically to “NPE loss.”

Mini-batch order, optimizer, learning-rate schedule, gradient clipping, stopping rule and checkpoint selection all affect the result. Keep the validation cohort separate by season or farm, and select epochs using a predeclared validation metric. The test cohort should not guide architecture or hyperparameter tuning. Store optimizer and scheduler state for true resume, along with random-generator states and data-loader position. A restarted job that changes these states is a new run, even if it writes to the same directory.

## Masking curriculum

Observation masking can make a model tolerate missing sensors, but it also changes the conditional distribution it learns. A curriculum may move from dense evidence to sparser evidence; the schedule should be tied to expected use and physical availability rather than a fashionable probability curve. If an input modality is required to identify a parameter, training should not claim meaningful inference when that modality is absent. The system may abstain or widen uncertainty when evidence is insufficient.

Evaluate the same held-out cases at several fixed masking levels and realistic sensor-outage patterns. Report rank/coverage diagnostics, proper scores and failure rates by modality and evidence count. An aggregate score can conceal failure when all soil evidence is missing. The schedule lab tests only a deterministic formula and boundary behavior; it cannot decide which masking distribution is realistic for the pilot.

## Diagnostics and release criteria

At minimum, monitor training and validation density losses, gradient norms, finite values, simulator failure fraction, parameter-range coverage, and diagnostic outcomes by season and masking level. Posterior diagnostics are described in Chapter 18. Checkpoint selection and early stopping must not use the final test block. A finite decreasing loss can still accompany collapsed posterior variance, parameter-support violations or a memorized simulator seed.

Use a failure triage sequence: first verify the data manifest and split; then verify prior support and transforms; then inspect tuple generation and observation masks; then test the density head on an analytic case; then inspect optimization stability; finally assess simulator mismatch and evaluation uncertainty. Preserve failed runs so that a later model is not accidentally compared with a more favorable subset.

## Compute estimates from project evidence

The repository's measured reference benchmark is recorded in `docs/benchmarks/edition1_performance.json` and `docs/HALO_READINESS.md`: 100 repetitions of a 243-day bundled wheat fixture took 200.2601 seconds after one warm-up, or 2.0026 seconds per call. These were identical repeated inputs, so the measurement is throughput, not 100 independent scenarios. The target “100 scenarios × 1 season < 1 s” failed for this reference engine. A 10-year × 50-scenario × 5-plot run was NOT RUN because a contiguous forcing bundle and whole-property runner were unavailable. The arithmetic estimate of 20,026 seconds for 10,000 reference seasons is an extrapolation from that rate, not a measured job.

The resumable 10,000-row synthetic callback runner measured 0.547436 seconds for orchestration only; it did not call AquaCrop. Keep that result separate from simulator s/season. A high-volume training budget should be estimated from the measured intended engine, expected failure rate, data IO, training, validation and reruns, then confirmed on a representative pilot batch.

## Alternatives and trade-offs

| Approach | Strength | Main cost or risk | When it is useful |
|---|---|---|---|
| Reference simulator for every tuple | Directly represents the selected engine | Expensive; throughput may be low | Small high-fidelity datasets or final evaluation |
| Emulator-generated tuples plus reference audits | Scales training while retaining spot checks | Adds approximation and support risks | Only after a separate promotion gate |
| Cached deterministic tuples | Reproducible and avoids repeated simulation | Storage, schema migration, stale cache | Stable model/data versions and repeated experiments |
| Online generation in training loop | Flexible augmentation | Harder resume, throughput and failure accounting | Small controlled experiments |

No option removes the need for versioned provenance and held-out evaluation. The choice depends on measured runtime and the consequences of simulation error.

## Common mistakes

- Saving generated arrays without a manifest or simulator identity.
- Treating an emulator output outside its support as a valid reference result.
- Using random row splits when multiple rows share a season or weather path.
- Resuming training without optimizer and RNG state.
- Reporting training loss as posterior calibration.
- Mixing simulator and emulator s/season measurements.
- Selecting a masking schedule from test performance.

## Key takeaways

- Training tuples are generated scientific data with lineage, not anonymous tensors.
- Checkpointing must verify chunk identities before resuming.
- The reference simulator and emulator have distinct status and error.
- Masking schedules define which conditional tasks the model sees.
- Evaluate posterior behavior by mask pattern and season block.
- The measured crop-simulator benchmark is about 2.0026 s per repeated fixture call; larger independent workloads remain unmeasured.

## Study questions

1. What fields are required to reproduce a training tuple?
2. Why is an emulator not automatically the reference simulator?
3. What does a content hash prove, and what does it not prove?
4. Why must optimizer and RNG state be checkpointed?
5. How can masking create unsupported conditional inference tasks?
6. What is the difference between simulator throughput and independent scenario throughput?
7. Why are train/test splits blocked by season?
8. Which diagnostics should be stratified by missingness?
9. What was measured by the 10,000-row callback benchmark?
10. Why is the 10,000-season reference runtime an estimate rather than an observation?

Answers are in Appendix E2. Chapter 22 develops sequential measurement design.

## Source notes

Measured timings and status are from `docs/benchmarks/edition1_performance.json` and `docs/HALO_READINESS.md`. The HALO tuple, masking and training functions remain stubs listed in Chapter 20. No neural training run or farm posterior is reported here.
''',
"22_design_plotpure.md": r'''# 22 — Experimental design and PlotPure

## What you will learn

This chapter connects uncertainty to the choice of the next measurement. It derives expected information gain and expected value of sample information, explains greedy sequential design, and treats remote-sensing pixel support explicitly for plots smaller than a nominal Sentinel-2 pixel. It also separates spectral unmixing from crop inference and distinguishes a synthetic geometry test from satellite validation.

## Prerequisites

Read Chapters 11, 18, 19 and 20. You need Bayes' rule, expected utility, covariance, simple optimization and a working understanding of raster pixels and coordinate reference systems.

## Labs in this chapter

Lab 22.1 enumerates a finite toy expected-information-gain problem. Lab 22.2 propagates pixel-mixing uncertainty through a linear unmixing model. Both use small synthetic arrays.

## Chapter in brief

Experimental design asks which feasible observation is most useful given current uncertainty and the downstream decision. Information gain measures expected reduction in parameter uncertainty, while EVSI measures expected improvement in a decision after seeing a measurement. These objectives can rank different actions. PlotPure addresses the spatial-support mismatch between a small plot and a much larger satellite pixel by modeling pixel mixtures and geometry rather than pretending every pixel is plot-pure. Mixed-pixel unmixing is an experimental/research component and requires endmember, point-spread, atmosphere, temporal and uncertainty assumptions. A mathematically successful toy NNLS fit does not validate crop-cover estimates from a real scene.

## Expected information gain

Let $\theta$ be uncertain model parameters, $a$ a candidate measurement action, and $Y_a$ its potential outcome. Expected information gain is mutual information, $\mathrm{EIG}(a)=\mathbb E_{\theta,Y_a}[\log p(\theta|Y_a,a)-\log p(\theta)]$. It measures expected posterior change in nats when logarithms are natural. A lower-bound estimator can substitute an approximate conditional posterior density, but its numerical reliability depends on the quality of that density and Monte Carlo sample size.

In a finite candidate problem, enumerate posterior parameter draws, simulate each candidate outcome conditional on each draw, and estimate the expected log-density contrast. Use common random numbers when comparing candidates if justified, report Monte Carlo error, and verify the estimator on a toy case with an analytic solution. A greedy policy selects the best next action, updates the posterior after observing it, and repeats. Greedy selection is a heuristic; it is not generally globally optimal under interactions or budget constraints.

## EVSI and feasibility

Information is not the same as value. For action $a$ and decision $d$, current expected utility is $U_0=\max_d \mathbb E_\theta U(d,\theta)$. After measurement, expected utility is $U_a=\mathbb E_{Y_a}[\max_d \mathbb E_{\theta|Y_a,a} U(d,\theta)]$. EVSI is $U_a-U_0$, before measurement cost. A low-cost observation with moderate information may be more valuable than an expensive, highly informative assay. Measurement availability, delay, reliability, staff time, consent and operational constraints belong in the feasible-action set.

Do not use an LLM to invent EIG scores. The posterior service and tested Monte Carlo implementation compute scores; a language model may explain documented inputs and limitations. Report assumptions and uncertainty, and allow the system to say that no candidate is sufficiently valuable or supported.

## Pixel support and mixed observations

A satellite pixel is an areal measurement with a spatial response function, not a point observation at the plot centroid. If a plot is smaller than one nominal pixel, a pixel can contain plot cover, neighboring land, bare ground, roads, shadows, and sensor point-spread contributions. The plot-to-pixel overlap is affected by the exact geometry and georegistration. A pure-pixel rule should therefore be verified rather than assumed; zero pure pixels is a possible and important result.

A linear mixture baseline writes observed spectrum $y_p\approx E a_p+\epsilon_p$, where $E$ contains endmember spectra and $a_p\geq0$ are abundances. Nonnegative least squares estimates coefficients under a specified spectral model. If one additionally constrains abundances to sum to one, that is a different optimization problem and must be stated. Real reflectance can depart from linear mixing due to multiple scattering, illumination, atmospheric correction, phenology and soil background. Endmember uncertainty must be propagated, not hidden by fitting a single fixed matrix.

PlotPure's intended chain separates geometry/rasterization, point-spread weights, spectral indices, temporal prior, mixture operator, uncertainty and downstream observation assembly. Each boundary can be unit-tested using controlled arrays, but remote-sensing validation needs real co-registered scenes and ground measurements. The current HALO PlotPure modules remain stubs; project readiness notes record only a synthetic uncertainty plumbing hook, not an operational satellite product.

## Uncertainty propagation

If a cover estimate is $\hat c=h(y,E,g)$ with spectrum $y$, endmembers $E$ and geometry $g$, uncertainty arises from measurement noise, endmember variability, geometry error and model discrepancy. A local first-order approximation uses a Jacobian covariance propagation, $\Sigma_c\approx J\Sigma J^T$, but nonlinear or constrained estimators may need posterior sampling or bootstrap that resamples appropriate blocks. Repeated pixels from one acquisition are spatially correlated; resampling individual pixels may understate uncertainty.

An observation store should retain value, sigma, modality, time, source and provenance. A satellite-derived cover value is MODEL_PREDICTED or ESTIMATED, depending on the declared method; it must not be relabeled MEASURED simply because the reflectance pixels were measured. The predicted cover remains distinct from the source imagery and from simulator output.

## Alternatives

| Method | Strength | Limitation | Appropriate use |
|---|---|---|---|
| EIG | Measures expected information about parameters | May ignore decision relevance and cost | Identifiability-focused sampling |
| EVSI | Tied to decision utility | Requires a defensible utility model | Action-oriented measurement planning |
| Greedy sequential design | Simple and interpretable | Can miss interaction/global optimum | Small staged measurement budget |
| Pure-pixel selection | Transparent when valid pixels exist | May select none for sub-pixel plots | Larger homogeneous fields with verified support |
| Linear unmixing | Fast, inspectable baseline | Simplifying spectral mixture assumptions | Controlled baseline and diagnostic |
| Temporal model | Uses seasonal structure | Can reinforce prior bias under shift | Repeated acquisition with ground checks |

## Common mistakes

- Ranking measurements by EIG alone when cost or decision value matters.
- Treating a greedy policy as a global optimum.
- Treating a pixel center or map screen position as plot geography.
- Assuming a sub-pixel plot has a pure satellite pixel.
- Forcing mixture weights to sum to one without declaring the model.
- Treating synthetic endmembers as validated spectra.
- Reporting a posterior mean without propagated support uncertainty.

## Key takeaways

- EIG measures parameter information; EVSI measures decision improvement.
- Feasibility and cost affect which action can be selected.
- Pixel support and plot geometry matter for small fields.
- NNLS is a baseline under explicit linear-mixture assumptions.
- Satellite-derived plot cover remains an inferred value with uncertainty and provenance.
- HALO design and PlotPure algorithms are currently stubs.

## Study questions

1. Define expected information gain and state its units.
2. How does EVSI differ from EIG?
3. Why can a greedy sequence miss the best batch of measurements?
4. What mixture components can contribute to a pixel covering a small plot?
5. How does NNLS differ from simplex-constrained unmixing?
6. Which uncertainty sources enter a plot-cover estimate?
7. Why does a synthetic unmixing test not establish satellite validity?
8. What does the current Sentinel hook demonstrate, and what is unmeasured?

Answers are in Appendix E2. Chapter 23 reviews the project's evidence and risks.

## Source notes

The HALO design and PlotPure contracts are in `farm_twin/halo/design.py` and `farm_twin/halo/plotpure/`; their signatures and status are reproduced in Chapter 20. Current seam evidence and limits are in `docs/HALO_READINESS.md`. No real satellite scene or agronomic cover validation is claimed.
''',
"23_novelty_critical_flaws.md": r'''# 23 — Novelty and critical flaws

## What you will learn

This chapter assesses what is distinctive in the Farm Twin design without claiming scientific novelty based on a long feature list. It then builds a severity-ranked risk register from the repository's measured evidence, including simulator mismatch, demo data, tiny sample size, missing field validation, uncertainty, remote-sensing support, agent safety and development-process risks.

## Prerequisites

Read Chapters 16, 17, 18, 20 and 22. A reviewer should distinguish an engineering contribution, a research hypothesis, an implemented feature and an experimentally validated result.

## Labs in this chapter

This chapter has no separate numerical lab; its main exercise is to write a preregistered falsification plan for a claimed contribution using Appendix G's reviewer questions.

## Chapter in brief

The project’s strongest potential contribution is architectural: a provenance-aware farm state, linked physical models, uncertainty and evidence gates, and a proposed connection between tiny plots and mixed remote-sensing observations. Those are design ambitions until measured against alternatives on independent field data. A harsh evaluation finds important limitations: the reference crop engine is slow, the native engine diverges, the emulator is not promoted, field data are sparse, sub-pixel remote sensing is not validated, and HALO is a stub skeleton. Agent workflows add security and governance risks. The correct response is a severity-ranked mitigation plan and narrow claims, not marketing language.

## What may be distinctive

Combining crop, soil-water, soil chemistry, solar, finance, uncertainty and interventions in one state transition is a meaningful integration challenge. Provenance and a separation of observations from predictions can improve traceability. Calibration candidates behind promotion gates are a sound governance pattern. The small-plot geometry makes mixed pixel support a relevant research question. These are potential engineering and research contributions, but a system design is not itself evidence of predictive accuracy or novelty over prior digital-twin platforms.

A novelty claim should identify the closest prior work, the exact difference, and a measurable evaluation. For PlotPure, for example, a contribution would require a defined operator, co-registered plot labels, a baseline comparison, season/field-blocked evaluation, uncertainty assessment and reproducible code. For a hierarchical twin, compare against a simpler calibrated crop model and transparent data assimilation. Until then, use terms such as proposed, implemented, tested, or experimentally validated with precision.

## Severity-ranked flaw register

| Severity | Evidence observed | Impact | Mitigation | Skeptical reviewer question |
|---|---|---|---|---|
| Critical | No independent field validation for the full coupled twin | Real-world accuracy is unknown | Collect preregistered multi-season plot outcomes and independent checks | Which measured cases were held out before tuning? |
| Critical | Reference simulator throughput measured at about 2.0026 s per repeated 243-day case; 100-case <1 s target failed | Large calibration workloads are expensive | Profile components; measure on representative cases; avoid extrapolated performance claims | Was speed measured end to end on independent cases? |
| Critical | HALO internals remain stubs; 77 callable definitions were AST-marked as stubs at Chapter 20 snapshot | Proposed inference and PlotPure systems are not operational | Implement later under separate evidence gates | Where is the executable inference artifact? |
| High | FastTwin held-out range flag false and held-out conformal coverage 0.73421; NOT PROMOTED | Emulator is not suitable as a default reference | Improve data and baseline, rerun season-blocked gate | Does the emulator beat the best simpler model out of sample? |
| High | Native crop engine is not reference-matched | Predictions can be systematically wrong | Keep reference engine default; native only explicit experimental | Which daily variable first diverges and why? |
| High | Pilot has few, small plots; Sentinel pixel support exceeds plot area | Remote-sensing label may be dominated by neighbors | Co-register imagery, measure pure-pixel counts, quantify mixture error | What is the effective spatial support of each label? |
| High | Soil/crop inputs can be missing or placeholder | Parameter uncertainty and transfer risk | Preserve nulls, provenance and must-show warnings | Were missing parameters fabricated or hidden? |
| High | One-season or synthetic-only diagnostics do not cover climate shift | Intervals may fail in a new season | Hold out multiple seasons and report blocked uncertainty | How many independent seasons support the claim? |
| Medium-high | Agent recommendations can be vulnerable to prompt injection and stale evidence | Unsafe or unsupported actions | Tool allowlists, approvals, replay-safe tokens, audit and refusal evaluations | Can untrusted documents authorize an intervention? |
| Medium | Coverage percentages and type ceilings may stagnate below goals | Maintenance and regression risks | Report current measured status; reduce ratchets incrementally | Were tests meaningful and run on current source? |
| Medium | Development history includes automated changes and large integration commits | Reviewability and attribution | Preserve commit-level evidence and release checklists | Can each claim be traced to a diff and test? |

## Evidence and its limits

The project history in Chapter 17 records changes and the verification state that was available at the time. It is not a substitute for scientific review. The December 2026 whole-project test run is engineering evidence: 258 passed, 17 skipped and 3 xfailed, with measured coverage 70%. That coverage is below the stated 75% goal. A passing software suite can reveal regressions, but it cannot establish that a crop response coefficient is correct under Rajasthan field conditions.

The model comparison evidence is also narrow. The pinned wheat fixture checks a selected reference implementation, while other crops may use placeholders. The D1 emulator remained unpromoted under its measured held-out evidence. The throughput test repeated identical fixture inputs. Each fact should constrain claims about transfer, calibration and speed. Do not generalize a wheat fixture to all crops or a callback benchmark to a full farm simulation.

## A falsification-first research plan

For every proposed contribution, state what result would count against it. Compare the coupled model with simpler baselines; freeze a cohort before tuning; block by season and field; include a missingness stress test; report measurement uncertainty; and publish null results. A remote-sensing claim should compare against no-satellite and naive-cover baselines. A recommendation claim should measure decision regret or utility, not only a parameter score. A calibration claim should be evaluated on outcomes independent of the calibration procedure.

Research data governance matters too. Obtain consent for field records, preserve deletion/export controls, document collection protocols, and avoid putting personal or geolocation-sensitive information in public artifacts. Share aggregated evidence when direct sharing would compromise privacy. A result that cannot be audited is difficult to reproduce, but reproducibility must not override participant privacy.

## Key takeaways

- The project has promising integration questions, not a demonstrated universal farm twin.
- Field validity remains the largest evidence gap.
- The reference performance target failed and the emulator remains NOT PROMOTED.
- HALO and PlotPure internals remain stubs.
- Small plot area makes satellite spatial support a core uncertainty, not a footnote.
- Measured software tests, model validation and experimental validation are distinct.
- Strong work includes explicit conditions that could falsify its claims.

## Study questions

1. What is the difference between a design contribution and a validated result?
2. Which evidence makes the crop-engine speed target a measured failure?
3. Why is the emulator not promoted?
4. What does “sub-pixel” imply for plot labels?
5. Which risk is critical and what evidence would lower its severity?
6. How can an agent be prevented from turning untrusted document text into an action?
7. Why is test coverage not model validity?
8. Design a falsification test for one claimed project contribution.

Answers are in Appendix E2. Chapter 24 maps the closest system-level alternatives.

## Source notes

Status and measurements are drawn from `docs/HALO_READINESS.md`, `docs/benchmarks/edition1_performance.json`, the December 2026 final report and test ledger. Commit history is summarized in Chapter 17. No new validation results are introduced here.
''',
"24_alternatives_atlas.md": r'''# 24 — Alternatives atlas

## What you will learn

This chapter compares the Farm Twin's proposed architecture with farm-management software, pure machine-learning yield prediction, process-model pipelines such as DSSAT/APSIM, and general digital-twin platforms. The aim is to select a baseline and integration boundary appropriate to the decision, not to declare one class universally superior.

## Prerequisites

Read Chapters 2, 12, 16 and 23. You should be able to distinguish data management, simulation, forecasting, optimization and decision support.

## Labs in this chapter

No algorithmic lab is needed. The exercise is to fill Appendix G's requirements matrix for one real deployment workflow before selecting architecture.

## Chapter in brief

Farm software may manage records and operations well without simulating crop physiology. Pure ML can forecast efficiently when representative outcomes exist, but often extrapolates poorly and does not expose mass balance. Process models encode mechanisms and scenarios but require calibrated inputs and can be computationally expensive. General digital-twin platforms provide infrastructure while leaving agricultural equations and validation to the project. A Farm Twin may combine these approaches, but should earn complexity through measured benefit, not feature accumulation. Integration should preserve source-system authority, versioning, licensing and data provenance.

## Comparison by system class

| Alternative | Strength | Limitation | Best fit | Farm Twin implication |
|---|---|---|---|---|
| Farm management / ERP software | Operational records, tasks, inventory and compliance | Often not a calibrated scientific simulator | Recordkeeping and execution | Integrate as a source of measured interventions rather than reimplementing every workflow |
| Pure ML yield prediction | Fast inference; can learn local empirical patterns | Needs representative labeled outcomes; weak extrapolation and causal interpretation | Forecasting with substantial historical data | Compare against it on held-out seasons; do not call correlation a physical twin |
| Crop process model | Mechanistic state transitions and scenario simulation | Parameterization, calibration, weather and model mismatch | Crop and water dynamics | Keep a pinned reference engine and explicit adapters |
| Crop-model package ecosystem | Mature crop-specific workflows | Licensing, platform compatibility, input burden | Research and operational crop planning | Assess a separate-process adapter when licence restrictions apply |
| Generic digital-twin platform | Identity, streaming, 3D/asset graph and cloud integration | Domain equations and validation are still external | Large industrial deployments | Use only where infrastructure savings exceed service and lock-in cost |
| Farm Twin | Cross-domain state and evidence-aware decisions | High integration burden; many components are experimental | Properties needing coupled trade-offs | Stage development and retain simple baselines at every gate |

## Choosing a crop-model boundary

DSSAT, APSIM, AquaCrop and other crop models differ in process representation, crop coverage, input conventions, licensing and validation evidence. Do not merge their source code without a licence review. Use a documented adapter that records executable version, input file hashes, environment, exit status and output parser version. When an external binary is missing, status is NOT RUN; silently substituting another crop model makes results incomparable.

Cross-simulator comparisons are audits, not interchangeable truth. Different outputs can reflect different model structures, parameterizations, calendars or boundary conditions. Align units, weather, initial soil water, crop cultivar, planting date and management before interpreting a residual. If the assumptions cannot be harmonized, report that limitation rather than claiming a consensus output.

## Choosing pure ML versus process models

A pure predictive model can outperform a process model for a narrow forecast if it has enough representative outcomes. Its validation should match deployment: hold out entire seasons, fields or regions as appropriate and avoid features unavailable at prediction time. A process model can support counterfactual interventions, but only to the extent its causal mechanisms and calibration are credible. Hybrid residual correction is a research step with a high evidence threshold; it should be compared with the best simpler baseline, not promoted from a random-row split.

The selection matrix should include data availability, explanation needs, uncertainty quality, cost, supported domain, intervention counterfactuals and maintenance. A measured workflow can be hybrid: a mature record system holds actual events; a process model projects water/crop state; a statistical calibration layer quantifies mismatch; and a decision optimizer evaluates constraints. Each boundary needs provenance and a fallback.

## Integration decision checklist

Before adopting a dependency, verify its current licence, release, platform support, input schema, test evidence, maintenance state and export path. Decide which system is authoritative for each value. Preserve raw exports and input hashes. Define what happens during provider downtime. Document a migration route so the farm’s data are not trapped in one vendor or one undocumented model artifact.

Operational simplicity can be a strong alternative. If a user only needs reminders or inventory, a full twin may add maintenance without decision value. Start from the decision and compare a minimum workflow against more complex options. Complexity is justified only when it changes a measurable outcome or captures a constraint that simpler systems miss.

## Key takeaways

- Farm records, ML forecasts, process simulation and twin platforms solve different problems.
- Use each external system behind a versioned, licensed adapter.
- A process-model output is not interchangeable with another model's output.
- Pure ML needs representative independent outcomes and deployment-time features.
- Choose the simplest system that changes a measurable decision.
- Preserve data exportability, authority, provenance and fallback behavior.

## Study questions

1. Which parts of a farm workflow are recordkeeping rather than simulation?
2. When might pure ML be preferable to a crop model?
3. Why must external model licences be evaluated before runtime integration?
4. What conditions must align before a cross-simulator audit is interpretable?
5. What evidence is needed for a hybrid residual model?
6. Which system should be authoritative for an actual irrigation event?
7. How would you compare a simple reminder system with the full twin?
8. What is a safe response when an external executable is unavailable?

Answers are in Appendix E2. Chapter 25 presents a bounded quantum research programme.

## Source notes

This comparison is architectural and does not claim a current product feature survey. External crop-model source code is not included in the repository. Check current licences and versions before procurement or integration.
''',
"25_quantum_research.md": r'''# 25 — A quantum-computing research programme

## What you will learn

This chapter explains qubits, gates, measurement, the Born rule, quantum circuit Born machines (QCBMs), matrix-product-state (MPS) Born machines, and quantum kernels. It proposes a controlled research programme for asking whether these methods improve posterior calibration or downstream decisions on small agricultural datasets. Free cloud access is a constrained way to learn and run small experiments; it is not a source of scientifically grounded synthetic farm data.

## Prerequisites

Read Chapters 18, 23 and 24. You need vectors, matrices, probability, basic optimization and an understanding of classical baselines. Quantum results should be evaluated on the same synthetic and held-out cases as classical methods.

## Labs in this chapter

Labs 25.1–25.3 implement a QCBM on a local statevector simulator, a NumPy MPS Born model, and a quantum-kernel Gram matrix compared with an RBF kernel for out-of-distribution detection. Local simulation is not quantum hardware evidence.

## Chapter in brief

A qubit is a normalized complex vector $|\psi\rangle=\alpha|0\rangle+\beta|1\rangle$; measurement in the computational basis yields 0 or 1 with probabilities $|\alpha|^2$ and $|\beta|^2$. Gates are unitary transformations, while measurement is stochastic. A QCBM parameterizes a circuit and uses measured bitstrings to fit a probability distribution. An MPS represents a many-qubit state through a chain of low-rank tensors and can be simulated classically when entanglement and bond dimension remain manageable. A quantum kernel estimates feature-state overlaps for a classical learner. None of these definitions implies an advantage for small farm data. Any claim must beat strong classical baselines under matched data, compute, tuning and evaluation.

## Qubits, gates and measurement

For one qubit, $|\alpha|^2+|\beta|^2=1$. A Hadamard gate maps $|0\rangle$ to $(|0\rangle+|1\rangle)/\sqrt2$, so repeated measurement gives approximately balanced bits. A phase gate changes relative phase, which can affect later interference even though it does not change computational-basis probabilities immediately. Two-qubit entangling gates create joint distributions that cannot be represented as independent per-qubit probabilities.

For a state vector $|\psi_\phi\rangle=U_\phi|0\cdots0\rangle$, a QCBM defines $p_\phi(z)=|\langle z|\psi_\phi\rangle|^2$. The Born rule turns amplitudes into probabilities. Training can minimize a divergence or use a kernel-based objective, but finite shots add sampling noise and hardware noise changes the realized distribution. For a normalized state, probabilities sum to one; test this invariant in every simulator.

## QCBM and MPS Born machines

A QCBM samples discrete outcomes directly. To model continuous agricultural variables, a separate encoding or dequantization step is required; that step can discard precision or impose arbitrary bins. Model evaluation should compare distributional fit, calibration and downstream utility, not just a training divergence. The number of qubits, circuit depth, parameter count, shots, compilation and hardware queue are all part of the compute budget.

An MPS state has the form $\psi(i_1,\ldots,i_n)=A^{[1]i_1}A^{[2]i_2}\cdots A^{[n]i_n}$ with internal bond dimension controlling representational capacity. Sequential contraction can sample outcomes and compute probabilities without representing an exponential-size vector explicitly. A classical MPS baseline is important: if it matches a small QCBM, hardware execution alone does not show a computational advantage.

## Quantum kernels

A feature map $U(x)$ embeds a classical input into a quantum state. A fidelity kernel can be defined $K(x,x')=|\langle0|U(x)^\dagger U(x')|0\rangle|^2$. A classical support-vector machine or kernel method then uses the estimated Gram matrix. The experimental question is not whether the circuit produces a matrix, but whether it improves held-out prediction, calibration or an out-of-distribution gate compared with RBF and other classical kernels under matched tuning.

Kernel matrices estimated from finite shots may fail to be exactly positive semidefinite. Record symmetrization, diagonal handling, shot count and any eigenvalue correction. An OOD gate needs a threshold chosen on training/validation data and evaluated on held-out seasons; selecting it after observing test labels is leakage. A quantum kernel may simply be a complicated classical feature map on small instances.

## Free tiers and limits checked 14 December 2026

IBM's official plan documentation described the Open Plan as allowing up to 10 minutes of quantum processing time per 28-day rolling window. IBM also reported a time-limited additional allocation for some active users; eligibility and allocation change, so verify the live account and current plan documentation before scheduling. [IBM Quantum plans](https://eu-de.quantum.cloud.ibm.com/docs/en/ibm-quantum-platform/plans-overview) and [IBM instances guide](https://qiskit.qotlabs.org/docs/guides/instances)

AWS's current Braket getting-started page described one hour per month of on-demand simulator time for the Free Tier, while the local SDK simulator runs on the user's own machine. Cloud services can create charges outside included allowances. Check the current pricing page, region, expiration conditions and account billing configuration before a job. [Amazon Braket getting started](https://aws.amazon.com/tr/braket/getting-started/) and [Braket pricing](https://aws.amazon.com/braket/pricing/)

These services are useful for education and small circuit experiments, with queue time, device availability, shot budgets, account conditions and pricing as constraints. Hardware access does not make a synthetic dataset scientifically valid. Do not use a quantum circuit to generate “realistic” crop, soil or weather training data unless a generative model has been specified, validated and documented; the circuit only samples the distribution encoded by its parameters.

## A–H controlled experiment design

Preregister the research question, metrics, data splits, simulator seeds and resource cap before running hardware experiments. Use the same small synthetic target for debugging, then a frozen set of real or independently generated cases only if available. All synthetic results remain labeled synthetic. Use season-blocked splits for any real observations and do not tune on test seasons.

| Arm | Method | Purpose |
|---|---|---|
| A | Empirical or Gaussian baseline | Minimum statistical reference |
| B | RBF-kernel classical model | Strong simple kernel baseline |
| C | Classical MPS Born machine | Tensor-network comparison |
| D | QCBM on local statevector | Validate circuit implementation without hardware noise |
| E | QCBM with sampled noise model | Estimate finite-shot/noise effects |
| F | Quantum hardware QCBM, if accessible within cap | Measure real execution behavior |
| G | Quantum feature-map kernel | Test kernel representation against RBF |
| H | Ablation and shuffled-label negative control | Detect leakage and spurious apparent gains |

Primary metrics should reflect the scientific target: held-out log score or proper score, calibration, interval coverage and width, OOD refusal behavior, and decision regret when a decision utility is specified. Report wall-clock time, shots, queue time, circuit depth, number of parameters, simulator time, classical optimization and all failed runs. A negative control should eliminate the apparent signal; if shuffled labels still score well, investigate leakage.

## Five proposed papers, not completed results

1. **Benchmark study:** compare A–H on small calibrated distributions with matched tuning and data.
2. **Tiny-data and hardware noise:** quantify when finite-shot noise overwhelms any representational gain.
3. **Compound extremes and CVaR:** test whether a generative model improves tail-risk estimation, not only mean fit.
4. **Kernel typicality gate:** assess whether quantum kernels improve held-out OOD rejection and calibrated abstention.
5. **Reproducibility harness:** package seeds, circuits, data hashes, runtime, licence and device metadata for repeatable evaluation.

These are proposed studies. No paper result is supplied by the existence of a lab, account or simulator. Statistical analysis should include paired bootstrap intervals at the independent case/season level and a predeclared multiplicity plan. Do not select one favorable arm from eight and report it without adjustment.

## Honest expectations

Small agricultural datasets, low qubit counts and noisy hardware make a practical quantum advantage unlikely without strong contrary evidence. Classical baselines are cheap, reproducible and often highly competitive on tabular tasks. A useful outcome can be a negative result showing that local simulation or hardware noise erases gains. The project should adopt a quantum method only if it delivers a measurable, reproducible improvement in a decision-relevant metric after paying for data encoding, shots, queue time, noise mitigation and maintenance.

## Key takeaways

- The Born rule converts quantum amplitudes into outcome probabilities.
- QCBM, MPS Born models and quantum kernels are different statistical constructions.
- Local simulation is not hardware validation or evidence of quantum advantage.
- Free-tier limits are time-sensitive and must be rechecked before use.
- Quantum-generated samples are only as meaningful as their specified and validated distribution.
- Compare against RBF and classical MPS baselines under matched evaluation.
- No quantum advantage is claimed for the Farm Twin.

## Study questions

1. How does the Born rule define measurement probabilities?
2. Why can a phase gate matter even when it initially leaves basis probabilities unchanged?
3. What distribution does a QCBM define?
4. How does MPS bond dimension affect model capacity and simulation cost?
5. Define a fidelity quantum kernel.
6. Why compare a quantum kernel with RBF?
7. What can free cloud tiers help test, and what can they not validate?
8. Why should a quantum-generated dataset not automatically be called realistic?
9. Which negative control belongs in the A–H design?
10. What outcome would justify adopting a quantum method?

Answers are in Appendix E2. Appendices F–H provide references, common questions and lab setup.

## Source notes

Quantum access limits were checked against official provider documentation on 14 December 2026 and should be rechecked before use. The five study ideas are proposals, not completed publications or evidence of advantage. Project HALO contains no quantum internals.
'''
}

def write_chapters() -> None:
    for name,text in CHAPTERS.items(): (CH/name).write_text(text.strip()+"\n",encoding="utf-8")

LAB_DATA={
"21_1_chunked_generation": {
"title":"Chunked, checkpointed and resumable tuple generation", "section":"Chapter 21, Chunking, checkpoints, and hashes", "sig":"generate_chunk(start: int, count: int, seed: int) -> tuple[list[dict[str, object]], str]", "steps":"Validate the range; derive a local Generator from the supplied seed; generate rows with stable global indices; serialize canonical JSON; return rows and a SHA-256 content hash.", "tests":"The same range and seed reproduce rows and hash; a different seed changes the hash; adjacent ranges have disjoint indices; invalid ranges fail.", "starter":"import numpy as np\ndef generate_chunk(start: int, count: int, seed: int) -> tuple[list[dict[str, object]], str]:\n    \"\"\"Return deterministic indexed toy tuples and SHA-256 of canonical JSON.\"\"\"\n    raise NotImplementedError\n", "ref":"import hashlib,json,numpy as np\ndef generate_chunk(start,count,seed):\n if start<0 or count<1 or seed<0: raise ValueError('invalid chunk')\n rng=np.random.default_rng(seed);rows=[{'index':i,'theta':float(rng.normal()),'y':float(rng.normal())} for i in range(start,start+count)]\n payload=json.dumps(rows,sort_keys=True,separators=(',',':'),allow_nan=False).encode();return rows,hashlib.sha256(payload).hexdigest()\n", "test":"import pytest\nfrom lab_solution import generate_chunk\ndef test_reproducible_and_indexed():\n a,h=generate_chunk(10,8,42);b,g=generate_chunk(10,8,42);assert a==b and h==g and [r['index'] for r in a]==list(range(10,18));assert len(set(r['index'] for r in a+generate_chunk(18,3,42)[0]))==11\ndef test_seed_and_range():\n assert generate_chunk(0,4,1)[1]!=generate_chunk(0,4,2)[1]\n with pytest.raises(ValueError): generate_chunk(-1,2,1)\n", "mut":"def generate_chunk(start,count,seed): return [],'0'*64\n", "hints":"Hint 1: hashes depend on a deterministic serialization.\nHint 2: use `json.dumps(rows, sort_keys=True, separators=(',', ':'))`.\nHint 3: local Generator → indexed rows → canonical bytes → SHA-256.\n"},
"21_2_masking_curriculum": {"title":"Masking curriculum schedule", "section":"Chapter 21, Masking curriculum", "sig":"keep_probability(epoch: int, total_epochs: int, dense_start: float = 0.95, sparse_end: float = 0.4) -> float", "steps":"Validate the epoch range and probabilities; map the epoch linearly from dense_start to sparse_end; clamp the last epoch exactly; keep the schedule deterministic and monotone.", "tests":"Start and end equal configured bounds; probabilities stay within [0,1]; schedule never increases; invalid bounds fail.", "starter":"def keep_probability(epoch: int, total_epochs: int, dense_start: float = 0.95, sparse_end: float = 0.4) -> float:\n    \"\"\"Return a deterministic linear keep-probability schedule in [0,1].\"\"\"\n    raise NotImplementedError\n", "ref":"import math\ndef keep_probability(epoch,total_epochs,dense_start=.95,sparse_end=.4):\n if total_epochs<2 or epoch<0 or epoch>=total_epochs or not all(math.isfinite(x) for x in [dense_start,sparse_end]) or not 0<=sparse_end<=dense_start<=1: raise ValueError('invalid schedule')\n return float(dense_start+(sparse_end-dense_start)*epoch/(total_epochs-1))\n", "test":"import pytest\nfrom lab_solution import keep_probability\ndef test_endpoints_monotonic_and_bounds():\n x=[keep_probability(e,11) for e in range(11)];assert x[0]==.95 and x[-1]==.4 and all(0<=v<=1 for v in x) and all(a>=b for a,b in zip(x,x[1:]))\ndef test_invalid_schedule():\n with pytest.raises(ValueError): keep_probability(11,11)\n with pytest.raises(ValueError): keep_probability(0,5,.2,.8)\n", "mut":"def keep_probability(epoch,total_epochs,dense_start=.95,sparse_end=.4): return dense_start\n", "hints":"Hint 1: endpoints should be exact.\nHint 2: linear interpolation uses `epoch/(total_epochs-1)`.\nHint 3: validate; compute fraction; interpolate; return float.\n"},
"21_3_mask_diagnostics": {"title":"Diagnostics stratified by masking level", "section":"Chapter 21, Diagnostics and release criteria", "sig":"coverage_by_mask(truth: np.ndarray, lower: np.ndarray, upper: np.ndarray, mask_fraction: np.ndarray) -> dict[float, float]", "steps":"Validate aligned finite vectors and ordered bounds; group by the supplied mask fraction; compute empirical interval coverage within each exact group; preserve the observed group keys.", "tests":"Hand-computed coverage is correct for each group; invalid interval ordering and mismatched dimensions fail.", "starter":"import numpy as np\ndef coverage_by_mask(truth: np.ndarray, lower: np.ndarray, upper: np.ndarray, mask_fraction: np.ndarray) -> dict[float, float]:\n    \"\"\"Return empirical coverage keyed by each observed mask fraction.\"\"\"\n    raise NotImplementedError\n", "ref":"import numpy as np\ndef coverage_by_mask(truth,lower,upper,mask_fraction):\n t,l,u,m=map(lambda x:np.asarray(x,float),(truth,lower,upper,mask_fraction))\n if t.ndim!=1 or any(x.shape!=t.shape for x in (l,u,m)) or not all(np.isfinite(x).all() for x in (t,l,u,m)) or (l>u).any() or ((m<0)|(m>1)).any(): raise ValueError('invalid arrays')\n return {float(k):float(np.mean((t[m==k]>=l[m==k])&(t[m==k]<=u[m==k]))) for k in np.unique(m)}\n", "test":"import numpy as np\nimport pytest\nfrom lab_solution import coverage_by_mask\ndef test_coverage_per_mask():\n out=coverage_by_mask(np.array([0,2,4,5]),np.array([-1,0,0,6]),np.array([1,1,5,7]),np.array([0,0,.5,.5]));assert out=={0.:.5,.5:.5}\ndef test_invalid_bounds():\n with pytest.raises(ValueError): coverage_by_mask(np.array([1]),np.array([2]),np.array([0]),np.array([0]))\n", "mut":"def coverage_by_mask(truth,lower,upper,mask_fraction): return {0.0:1.0}\n", "hints":"Hint 1: aggregate within each mask stratum.\nHint 2: coverage is the mean of `lower <= truth <= upper`.\nHint 3: validate aligned vectors; iterate unique mask levels; return observed proportions.\n"}
}

LAB_DATA.update({
"22_1_nested_eig": {"title":"Nested Monte Carlo expected information gain", "section":"Chapter 22, Expected information gain", "sig":"finite_eig(prior: np.ndarray, outcomes: np.ndarray) -> float", "steps":"Use paired finite samples: rows are prior parameter draws and columns are simulated outcomes under one measurement. Estimate mutual information from the empirical joint and product of marginals with smoothed categorical counts; reject an empty or misaligned design.", "tests":"A perfectly associated binary table has positive information; an independent table has value near zero under the stated add-one smoothing; invalid dimensions fail.", "starter":"import numpy as np\ndef finite_eig(prior: np.ndarray, outcomes: np.ndarray) -> float:\n    \"\"\"Estimate categorical mutual information from paired draws (n,).\"\"\"\n    raise NotImplementedError\n", "ref":"import numpy as np\ndef finite_eig(prior,outcomes):\n x=np.asarray(prior);y=np.asarray(outcomes)\n if x.ndim!=1 or y.shape!=x.shape or len(x)<2: raise ValueError('invalid paired draws')\n xs,xi=np.unique(x,return_inverse=True);ys,yi=np.unique(y,return_inverse=True);joint=np.ones((len(xs),len(ys)),float)\n np.add.at(joint,(xi,yi),1);joint/=joint.sum();px=joint.sum(1);py=joint.sum(0);return float(np.sum(joint*np.log(joint/(px[:,None]*py[None,:]))))\n", "test":"import numpy as np\nimport pytest\nfrom lab_solution import finite_eig\ndef test_dependence_and_independence():\n x=np.tile([0,1],100);assert finite_eig(x,x)>.5;assert finite_eig(x,np.repeat([0,1],100))<.02\ndef test_invalid_pairs():\n with pytest.raises(ValueError): finite_eig(np.array([1]),np.array([1]))\n", "mut":"def finite_eig(prior,outcomes): return 0.0\n", "hints":"Hint 1: mutual information compares joint frequency to the product of marginals.\nHint 2: `sum(pxy * log(pxy/(px*py)))`.\nHint 3: count pairs; normalize; compute marginals; sum log ratio.\n"},
"22_2_unmix_uncertainty": {"title":"Unmixing coefficient uncertainty by bootstrap", "section":"Chapter 22, Uncertainty propagation", "sig":"bootstrap_abundance(spectrum: np.ndarray, endmembers: np.ndarray, sigma: float, n_boot: int, seed: int) -> np.ndarray", "steps":"Validate spectrum/endmember shapes and positive measurement sigma; use an explicit Generator; add Gaussian observation perturbations; solve nonnegative least squares for each replicate; return the abundance matrix without labelling it field uncertainty.", "tests":"Seeded call is repeatable; returned values are nonnegative with expected dimensions; positive perturbation yields replicate variation for a nondegenerate fixture.", "starter":"import numpy as np\ndef bootstrap_abundance(spectrum: np.ndarray, endmembers: np.ndarray, sigma: float, n_boot: int, seed: int) -> np.ndarray:\n    \"\"\"Return bootstrap NNLS abundances with shape (n_boot, n_components).\"\"\"\n    raise NotImplementedError\n", "ref":"import numpy as np\nfrom scipy.optimize import nnls\ndef bootstrap_abundance(spectrum,endmembers,sigma,n_boot,seed):\n x=np.asarray(spectrum,float);e=np.asarray(endmembers,float)\n if x.ndim!=1 or e.ndim!=2 or e.shape[0]!=len(x) or sigma<=0 or n_boot<2 or seed<0 or not np.isfinite(x).all() or not np.isfinite(e).all(): raise ValueError('invalid inputs')\n rng=np.random.default_rng(seed);return np.stack([nnls(e,x+rng.normal(0,sigma,len(x)))[0] for _ in range(n_boot)])\n", "test":"import numpy as np\nimport pytest\nfrom lab_solution import bootstrap_abundance\ndef test_seeded_nonnegative_replicates():\n e=np.array([[1.,0.],[0.,1.],[1.,1.]]);x=e@np.array([.3,.7]);a=bootstrap_abundance(x,e,.05,100,44);assert a.shape==(100,2) and np.all(a>=0) and np.std(a[:,0])>0;assert np.array_equal(a,bootstrap_abundance(x,e,.05,100,44))\ndef test_invalid_sigma():\n with pytest.raises(ValueError): bootstrap_abundance(np.ones(2),np.eye(2),0,10,1)\n", "mut":"import numpy as np\ndef bootstrap_abundance(spectrum,endmembers,sigma,n_boot,seed): return np.zeros((n_boot,np.asarray(endmembers).shape[1]))\n", "hints":"Hint 1: uncertainty here is conditional on fixed endmembers.\nHint 2: perturb observations using the caller's seeded Generator.\nHint 3: repeat noise draw; solve NNLS; stack coefficient vectors.\n"},
"25_1_qcbm": {"title":"QCBM on a local statevector simulator", "section":"Chapter 25, QCBM", "sig":"born_probabilities(state: np.ndarray) -> np.ndarray", "steps":"Validate a finite complex state vector; normalize only if the task explicitly requests it (here reject non-unit states); compute squared amplitudes; ensure probabilities sum to one.", "tests":"The equal superposition state produces [0.5,0.5]; basis state gives a one-hot distribution; non-normalized state is rejected.", "starter":"import numpy as np\ndef born_probabilities(state: np.ndarray) -> np.ndarray:\n    \"\"\"Return computational-basis probabilities for a normalized state vector.\"\"\"\n    raise NotImplementedError\n", "ref":"import numpy as np\ndef born_probabilities(state):\n z=np.asarray(state,complex)\n if z.ndim!=1 or len(z)<2 or len(z)&(len(z)-1) or not np.isfinite(z).all() or not np.isclose(np.vdot(z,z).real,1.,atol=1e-12): raise ValueError('state must be normalized power-of-two vector')\n return np.abs(z)**2\n", "test":"import numpy as np\nimport pytest\nfrom lab_solution import born_probabilities\ndef test_born_rule():\n assert np.allclose(born_probabilities(np.array([1,1],complex)/np.sqrt(2)),[.5,.5]);assert np.array_equal(born_probabilities(np.array([0,1],complex)),[0,1])\ndef test_normalization_required():\n with pytest.raises(ValueError): born_probabilities(np.array([1,1],complex))\n", "mut":"import numpy as np\ndef born_probabilities(state): return np.ones(len(state))/len(state)\n", "hints":"Hint 1: amplitudes are not probabilities.\nHint 2: Born probabilities are `abs(state)**2`.\nHint 3: check power-of-two length, norm, square magnitude and return.\n"},
"25_2_mps_born": {"title":"NumPy MPS Born sampling", "section":"Chapter 25, MPS Born machines", "sig":"sample_product_mps(probabilities: np.ndarray, n_samples: int, rng: np.random.Generator) -> np.ndarray", "steps":"Validate independent per-site Bernoulli probabilities; draw an `(n_samples,n_sites)` binary array from the explicit Generator. This is a bond-dimension-one product MPS baseline, not an entangled model.", "tests":"Shape, binary support and seeded repeatability; empirical site frequencies approach configured probabilities within a Monte Carlo tolerance.", "starter":"import numpy as np\ndef sample_product_mps(probabilities: np.ndarray, n_samples: int, rng: np.random.Generator) -> np.ndarray:\n    \"\"\"Sample a bond-dimension-one product Born model; return (samples, sites).\"\"\"\n    raise NotImplementedError\n", "ref":"import numpy as np\ndef sample_product_mps(probabilities,n_samples,rng):\n p=np.asarray(probabilities,float)\n if p.ndim!=1 or not len(p) or not np.isfinite(p).all() or ((p<0)|(p>1)).any() or n_samples<1: raise ValueError('invalid product probabilities')\n return (rng.random((n_samples,len(p)))<p).astype(np.int8)\n", "test":"import numpy as np\nimport pytest\nfrom lab_solution import sample_product_mps\ndef test_shape_seed_and_frequency():\n p=np.array([.2,.7]);a=sample_product_mps(p,10000,np.random.default_rng(31));b=sample_product_mps(p,10000,np.random.default_rng(31));assert a.shape==(10000,2) and np.array_equal(a,b) and set(np.unique(a))<={0,1} and np.allclose(a.mean(0),p,atol=.02)\ndef test_invalid_probabilities():\n with pytest.raises(ValueError): sample_product_mps(np.array([1.2]),4,np.random.default_rng(1))\n", "mut":"import numpy as np\ndef sample_product_mps(probabilities,n_samples,rng): return np.zeros((n_samples,len(probabilities)),dtype=int)\n", "hints":"Hint 1: this starter is the simplest MPS: independent sites.\nHint 2: draw a uniform array and compare each column with its probability.\nHint 3: validate; use `rng.random((n_samples,n_sites)) < probabilities`.\n"},
"25_3_quantum_kernel": {"title":"Quantum-kernel Gram matrix versus RBF", "section":"Chapter 25, Quantum kernels", "sig":"rbf_gram(x: np.ndarray, gamma: float) -> np.ndarray", "steps":"Validate a finite matrix and positive gamma; compute squared pairwise Euclidean distances; apply the RBF kernel; return a symmetric Gram matrix with unit diagonal.", "tests":"Symmetry, unit diagonal, and positive-semidefinite eigenvalues within floating-point tolerance; invalid gamma fails.", "starter":"import numpy as np\ndef rbf_gram(x: np.ndarray, gamma: float) -> np.ndarray:\n    \"\"\"Return RBF Gram matrix as a classical baseline for a quantum kernel.\"\"\"\n    raise NotImplementedError\n", "ref":"import numpy as np\ndef rbf_gram(x,gamma):\n a=np.asarray(x,float)\n if a.ndim!=2 or not len(a) or gamma<=0 or not np.isfinite(a).all() or not np.isfinite(gamma): raise ValueError('invalid features')\n d=((a[:,None,:]-a[None,:,:])**2).sum(-1);return np.exp(-gamma*d)\n", "test":"import numpy as np\nimport pytest\nfrom lab_solution import rbf_gram\ndef test_gram_properties():\n k=rbf_gram(np.array([[0.],[1.],[2.]]),.5);assert np.allclose(k,k.T) and np.allclose(np.diag(k),1) and np.linalg.eigvalsh(k).min()>-1e-10\ndef test_invalid_gamma():\n with pytest.raises(ValueError): rbf_gram(np.ones((2,1)),0)\n", "mut":"import numpy as np\ndef rbf_gram(x,gamma): return np.ones((len(x),len(x)))\n", "hints":"Hint 1: begin with a strong classical baseline.\nHint 2: `Kij = exp(-gamma * ||xi-xj||^2)`.\nHint 3: pairwise differences; squared norm; exponential; test PSD.\n"}
})

def write_labs()->None:
    PRIV.mkdir(exist_ok=True)
    for slug,d in LAB_DATA.items():
        lab=LABS/f"lab{slug}";lab.mkdir(exist_ok=True)
        title=d["title"]
        number=slug.split('_',2)
        shown=f"{number[0]}.{number[1]}"
        readme=f'''# Lab {shown} — {title}

**Goal:** implement a generic exercise for {d['section']}. Estimated time: 60–90 minutes. Prerequisites: Python, NumPy and pytest. This toy uses synthetic data and is not a HALO implementation.

## What to create

Implement `{d['sig']}` in `lab_solution.py`. Follow the input and output contracts stated by the signature and docstring in `starter.py`.

## Steps

{d['steps']}

## Graded hints

{d['hints']}

## Run on Windows PowerShell

From the project root: `python -m pytest -q docs/book/labs/{lab.name}/test_lab.py`. To run the private three-way gate: `python tools/book_labs_check.py {lab.name}`. Expected runtime is under two seconds on CPU.

## What the tests check

`test_lab.py` checks: {d['tests']} The lab checker additionally confirms that the starter fails, the ignored reference passes, and a deliberate mutant fails.

## Common pitfalls

Do not use global random state, skip validation, or turn an unknown input into a plausible value. Keep a hash separate from the readable provenance. Tests here establish toy behavior only.

## Extensions

Add property-based cases and test how the contract behaves at its boundaries. Record the seed and verify behavior under a second seed. Preserve deterministic outputs for identical inputs.

## Link to HALO

Conceptual preparation for the Chapter 20 training and diagnostic contracts; these exercises do not import or implement any file under `farm_twin/halo/`.
'''
        (lab/"README.md").write_text(readme,encoding="utf-8");(lab/"starter.py").write_text(d["starter"],encoding="utf-8");(lab/"test_lab.py").write_text(d["test"],encoding="utf-8");(lab/"hints.md").write_text(d["hints"],encoding="utf-8");(PRIV/f"{lab.name}.py").write_text(d["ref"],encoding="utf-8");(PRIV/f"{lab.name}_wrong.py").write_text(d["mut"],encoding="utf-8")

def write_appendix_scaffold()->None:
    pass

if __name__=="__main__":
    write_chapters();write_labs();print("Wrote Chapters 21–25 and five required generic labs")
