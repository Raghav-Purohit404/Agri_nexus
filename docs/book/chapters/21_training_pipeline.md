# 21 — Training pipeline and compute

## What you will learn

The key engineering skill is preserving the relationship between a scientific simulator and the statistical procedure trained from its outputs. At every boundary, readers should be able to answer what generated a value, which uncertainty was represented, and what evidence would invalidate the result. A pipeline can be perfectly reproducible and still reproduce a biased simulator. Conversely, a scientifically credible model can become irreproducible if tuple generation, masks, or seeds are lost. The chapter therefore treats lineage and validity as separate responsibilities. The exercises isolate mechanics that can be tested locally, while the release criteria identify evidence that cannot be supplied by toy arrays alone.

This chapter follows simulated evidence from prior draws through a training tuple, a neural objective, masking and evaluation. It explains the simulator/emulator distinction, the meaning of an in-range guard, checkpointed chunk generation, training losses, optimizer schedules, and diagnostics at multiple missingness levels. The project’s real compute measurements are separated from estimates, and no unmeasured HALO workload is reported as completed.

## Prerequisites

A season block means all records sharing the relevant seasonal forcing and outcome process stay together during partitioning. Depending on the claim, field or management zone may also define a grouping boundary. Randomly splitting rows from one season can produce apparently strong validation because nearly identical weather, management and latent conditions occur on both sides. Readers should be comfortable distinguishing epistemic uncertainty about parameters from stochastic observation noise and simulator variability. They should also know that an optimizer's checkpoint is more than its neural weights: the scheduler, optimizer moments, data position and random states affect the continuation of training.

Read Chapters 18–20. You should understand data loaders, stochastic optimization, conditional density losses, set masks, basic hashing, and season-blocked validation. A training row is not automatically an independent observation: multiple synthetic scenarios can share a weather year, parameter draw, simulator version, or data-generating block.

<!-- section note -->

For reproducibility, treat each season as a possible shared cause rather than a row label. If a data set contains several plots from the same season, all related observations should normally remain in one evaluation block. The exact grouping follows the claim, but it must be chosen before tuning.

## Labs in this chapter

Lab 21.1 tests deterministic chunk identifiers, atomic completion metadata and resumption after interruption. Lab 21.2 tests a masking schedule at boundary epochs and verifies that it returns valid probabilities. Lab 21.3 reports errors by missingness stratum instead of collapsing them into one average. These labs intentionally use callbacks and controlled arrays so their contracts can be inspected quickly. They do not invoke AquaCrop, draw from the project prior, fit a posterior, or establish that any selected mask distribution resembles field operations. Their passing status is engineering evidence only.

Three labs cover resumable chunk generation, a masking curriculum schedule, and diagnostics stratified by mask rate. The tasks use deterministic toy callbacks and NumPy arrays. Their tests check engineering contracts, not HALO training or farm validity.

<!-- section note -->

The intended checks cover deterministic resume behavior, valid masking probabilities and stratified diagnostics. Run each lab from the repository root and read its README for the exact command. Starter failures are expected; reference passes and deliberate mutant failures are the meaningful contract checks.

## Chapter in brief

An important design decision is where to place the boundary between generation and learning. Offline generation improves auditability and permits expensive scientific outputs to be reviewed before training; online generation can diversify examples but couples simulator failures to optimizer timing. Either design needs a manifest with attempted, completed and failed counts. Predeclared acceptance criteria should include data integrity, calibration metrics, subgroup behavior and a reference-simulator audit where an emulator is involved. Compute estimates should include reruns and evaluation, not just one forward pass. This is especially important when the intended research workload is much larger than the benchmark that has actually been executed.

A training pipeline is a reproducible experiment, not a loop around an optimizer. Each tuple must retain its parameter draw, context, forcing identity, observation mask, simulator identity and provenance. If an emulator generates tuples, its in-range support guard and promotion status are part of the evidence; extrapolated emulator output must not silently replace the reference simulator. A masking curriculum changes the training distribution and therefore must be evaluated at each relevant missingness regime. Training loss is only one diagnostic. Calibration, posterior predictive checks, predictive scores, subgroup behavior and independent season blocks all matter. Compute planning must use measured simulator throughput and report when a proposed run was not executed.

## From a prior draw to a training tuple

Let a prior draw be $\theta_i$, contextual covariates be $c_i$, and a season-preserving weather path be $w_i$. A scientific simulator produces a latent trajectory $x_i=F(\theta_i,c_i,w_i;v)$, where $v$ identifies the simulator version and input bundle. An observation operator samples times and modalities and adds a measurement process, yielding $y_i=G(x_i,\eta_i; m_i)$ with error variables $\eta_i$ and mask $m_i$. A training record should be able to reconstruct every term that contributed to the pair $(y_i,\theta_i)$.

This tuple has more metadata than a pair of arrays. It includes input hashes, parameter and prior versions, weather record identifiers, random seeds or seed derivation, crop-engine identity, observation schedule, units, provenance and schema version. A model trained on tuples without this lineage cannot be reproducibly calibrated when a future observation arrives. Failures must remain in the log with an error classification; dropping simulator failures can induce selection bias when failure probability depends on parameter values.

## Simulator and emulator in the loop

A support guard is only meaningful if its features and threshold are frozen using training evidence and its behavior is tested on held-out blocks. If the guard accepts an input, that means only that the input falls inside a defined support region; it does not guarantee a small prediction error. Audit samples should include points near the guard boundary and scientifically important extremes. The simulator fallback must preserve the same units and output schema, while recording why the fallback occurred. If fallback is impossible, return an explicit unsupported result rather than silently extrapolating. Promotion compares the emulator against the strongest simpler baseline under the same blocked evaluation.

The reference simulator is the scientific implementation against which the intended process is defined. An emulator approximates simulator outputs and can reduce the cost of generating large training sets. It does not become the reference merely because it is faster. Its prediction domain must be represented by a versioned support guard, and predictions outside that domain must use the documented reference fallback or return an explicit unsupported status.

Training on an emulator can create a second approximation layer: posterior error reflects both density estimation and emulator error. A valid comparison uses paired inputs, includes reference simulator evaluations on held-out parameter/context regions, and evaluates errors that matter for the posterior and decision. If the emulator has not passed the project's season-blocked promotion gate, it remains NOT PROMOTED. A fast neural posterior trained on an untrusted emulator is not a shortcut to scientific validation.

## Chunking, checkpoints, and hashes

Chunk size is a systems parameter with scientific consequences: overly small chunks create metadata and scheduling overhead, while large chunks make recovery expensive and can conceal localized failures. Choose a chunk size from measured throughput, storage and expected interruption rate, then record that decision in the run manifest. A completion marker should be written only after the data artifact is durable and its digest has been checked. Resume logic should reject a changed prior, simulator build or input bundle unless a new run identifier is created. Retaining a compact failure record makes it possible to determine whether difficult parameter regions were selectively lost.

Large tuple jobs should be divided into deterministic chunks. Each chunk records its index, input manifest hash, random-state derivation, simulator version, row count, output content hash and status. A checkpoint should be committed atomically only after output rows and their manifest agree. On resume, the runner verifies prior chunk hashes before continuing; it does not skip corrupted data or rerun a different parameter draw under the same row identifier.

Content hashes establish byte identity, not correctness. A hash of a mislabeled result remains a hash of a mislabeled result. Retain readable provenance alongside hashes and use deterministic serialization. Distinguish a code commit, an input data hash, a simulator identity and an artifact hash. Include failures and incomplete chunks in the job summary so that the denominator of the generated dataset is visible.

## Objectives and optimization

For neural posterior estimation, a common objective is empirical negative log density, $\mathcal L_{NPE}=-N^{-1}\sum_i \log q_\phi(\theta_i|y_i,c_i)$. This is a proper density objective when tuples follow the target joint distribution and the density is normalized. It does not directly guarantee conditional calibration for every mask pattern, crop or region. Flow-matching heads have different training objectives and solver costs; report the exact objective selected by the implementation rather than referring generically to “NPE loss.”

Mini-batch order, optimizer, learning-rate schedule, gradient clipping, stopping rule and checkpoint selection all affect the result. Keep the validation cohort separate by season or farm, and select epochs using a predeclared validation metric. The test cohort should not guide architecture or hyperparameter tuning. Store optimizer and scheduler state for true resume, along with random-generator states and data-loader position. A restarted job that changes these states is a new run, even if it writes to the same directory.

## Masking curriculum

A curriculum may improve optimization while creating a mismatch with deployment if the later schedule overrepresents rare sensor outages. Define a target deployment distribution from operational evidence when available; until then label the schedule as a design assumption. Include structured outages such as all water observations missing or a long sensor gap, not only independent Bernoulli masks. Correlated missingness can be more damaging because it removes an entire information source. Report both conditional performance and refusal behavior. A model that abstains when evidence is inadequate can be safer than one that returns a narrow posterior simply because the training objective rewards confident density estimates.

Observation masking can make a model tolerate missing sensors, but it also changes the conditional distribution it learns. A curriculum may move from dense evidence to sparser evidence; the schedule should be tied to expected use and physical availability rather than a fashionable probability curve. If an input modality is required to identify a parameter, training should not claim meaningful inference when that modality is absent. The system may abstain or widen uncertainty when evidence is insufficient.

Evaluate the same held-out cases at several fixed masking levels and realistic sensor-outage patterns. Report rank/coverage diagnostics, proper scores and failure rates by modality and evidence count. An aggregate score can conceal failure when all soil evidence is missing. The schedule lab tests only a deterministic formula and boundary behavior; it cannot decide which masking distribution is realistic for the pilot.

## Diagnostics and release criteria

A release decision should be based on a versioned table of gates, not visual inspection of a loss curve. Specify tolerances and cohorts before evaluation, show uncertainty intervals at the independent-block level, and preserve failed candidate reports. A good average proper score does not excuse catastrophic errors on one crop or evidence regime. Calibration plots should be supplemented with rank-based checks and posterior predictive comparisons because each detects different pathologies. If the candidate fails a gate, the next action should be a documented diagnosis, not repeated tuning against the final test cohort. Retraining after test inspection requires a new untouched evaluation cohort.

At minimum, monitor training and validation density losses, gradient norms, finite values, simulator failure fraction, parameter-range coverage, and diagnostic outcomes by season and masking level. Posterior diagnostics are described in Chapter 18. Checkpoint selection and early stopping must not use the final test block. A finite decreasing loss can still accompany collapsed posterior variance, parameter-support violations or a memorized simulator seed.

Use a failure triage sequence: first verify the data manifest and split; then verify prior support and transforms; then inspect tuple generation and observation masks; then test the density head on an analytic case; then inspect optimization stability; finally assess simulator mismatch and evaluation uncertainty. Preserve failed runs so that a later model is not accidentally compared with a more favorable subset.

## Compute estimates from project evidence

The repository's measured reference benchmark is recorded in `docs/benchmarks/edition1_performance.json` and `docs/HALO_READINESS.md`: 100 repetitions of a 243-day bundled wheat fixture took 200.2601 seconds after one warm-up, or 2.0026 seconds per call. These were identical repeated inputs, so the measurement is throughput, not 100 independent scenarios. The target “100 scenarios × 1 season < 1 s” failed for this reference engine. A 10-year × 50-scenario × 5-plot run was NOT RUN because a contiguous forcing bundle and whole-property runner were unavailable. The arithmetic estimate of 20,026 seconds for 10,000 reference seasons is an extrapolation from that rate, not a measured job.

The resumable 10,000-row synthetic callback runner measured 0.547436 seconds for orchestration only; it did not call AquaCrop. Keep that result separate from simulator s/season. A high-volume training budget should be estimated from the measured intended engine, expected failure rate, data IO, training, validation and reruns, then confirmed on a representative pilot batch.

## Alternatives and trade-offs

The choice among these approaches should be made with an end-to-end pilot: generate a small named cohort, validate its lineage, train one baseline, and measure both scientific quality and wall-clock cost. Caching is most useful when the simulator and schema are stable; a cache key that omits a parameter version is a reproducibility defect. Online generation is justified when it adds meaningful support coverage, not merely because it is convenient. Emulator-based generation becomes attractive only when its error budget is small relative to the inference target and its guard/fallback behavior is explicit. A hybrid system may route common inputs to an emulator and critical or boundary cases to the reference engine.

| Approach | Strength | Main cost or risk | When it is useful |
|---|---|---|---|
| Reference simulator for every tuple | Directly represents the selected engine | Expensive; throughput may be low | Small high-fidelity datasets or final evaluation |
| Emulator-generated tuples plus reference audits | Scales training while retaining spot checks | Adds approximation and support risks | Only after a separate promotion gate |
| Cached deterministic tuples | Reproducible and avoids repeated simulation | Storage, schema migration, stale cache | Stable model/data versions and repeated experiments |
| Online generation in training loop | Flexible augmentation | Harder resume, throughput and failure accounting | Small controlled experiments |

No option removes the need for versioned provenance and held-out evaluation. The choice depends on measured runtime and the consequences of simulation error.

## Common mistakes

Do not count generated rows as independent evidence when they share a small number of season blocks. Do not use test metrics to choose the masking schedule, checkpoint epoch or support boundary. Do not assume hashing guarantees semantic correctness, or that a completed chunk contains the intended simulator version. Avoid reporting a callback benchmark as crop-engine throughput. Another frequent error is treating a finite validation loss as evidence that uncertainty is calibrated; proper scores, coverage, rank diagnostics and held-out blocks answer different questions. Preserve simulator failures and abstentions in denominators. Finally, do not call a proposed run measured until the job completed and its logs, manifests and output hashes can be inspected.

- Saving generated arrays without a manifest or simulator identity.
- Treating an emulator output outside its support as a valid reference result.
- Using random row splits when multiple rows share a season or weather path.
- Resuming training without optimizer and RNG state.
- Reporting training loss as posterior calibration.
- Mixing simulator and emulator s/season measurements.
- Selecting a masking schedule from test performance.

## Key takeaways

The stage from prior to training example is a scientific data-generation process with explicit assumptions. Chunking and checkpointing improve recovery only when manifests and random-state derivation are complete. Masking creates a family of conditional inference tasks and must be evaluated by evidence regime. An emulator's support guard is a policy boundary rather than a certificate of accuracy. Separate throughput, statistical performance and external validity in reports. A small, auditable pilot is a prerequisite for defensible compute planning; extrapolation from one repeated fixture is useful only when clearly labeled as an estimate.

- Training tuples are generated scientific data with lineage, not anonymous tensors.
- Checkpointing must verify chunk identities before resuming.
- The reference simulator and emulator have distinct status and error.
- Masking schedules define which conditional tasks the model sees.
- Evaluate posterior behavior by mask pattern and season block.
- The measured crop-simulator benchmark is about 2.0026 s per repeated fixture call; larger independent workloads remain unmeasured.

## Study questions

Use the questions to inspect a real manifest rather than answer from memory. For each proposed training tuple, identify the parameter draw, simulator version, forcing block, observation process, mask, uncertainty model and output hash. Then ask which fields would change if the tuple were regenerated under a new code commit. For an emulator proposal, identify its support boundary, fallback rule, paired reference audit and blocked promotion metric. Finally, separate the claims that can be tested with a unit test from those requiring independent seasons or real observations. These distinctions are central to a reproducible inference pipeline.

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

The stated benchmark values are copied from the named project artifacts and describe only their measured scope. A repeated fixture benchmark measures repeated-call throughput under one input pattern; it does not quantify scenario diversity, data-loading overhead or training time. The 10,000-row callback timing measures orchestration alone. These results should be refreshed if the engine, hardware, Python version or benchmark protocol changes. Where this chapter gives design recommendations rather than measured project behavior, they are presented as engineering guidance and not as completed HALO functionality.

Measured timings and status are from `docs/benchmarks/edition1_performance.json` and `docs/HALO_READINESS.md`. The HALO tuple, masking and training functions remain stubs listed in Chapter 20. No neural training run or farm posterior is reported here.

<!-- section note -->

The repository artifacts are the authority for project measurements and should be opened before reuse. Their numbers describe the recorded machine and protocol, not a general performance guarantee. New runs should record hardware, interpreter, versions, warm-up, repetitions and input identity.
