# 19 — Set-based neural architectures for farm observations

## What you will learn

You will also learn to connect each mathematical property to a test. Permute the input and compare the output under the correct invariant or equivariant rule; append masked padding and verify it does not change a pooled representation; and compare shrinkage against an analytic posterior. This turns abstract architecture claims into falsifiable implementation contracts.

Farm observations arrive as variable-sized, irregular sets: a soil report, weather summaries, sensor readings, photos, satellite products, and field notes may have different modalities, units, uncertainties, and timestamps. This chapter explains why a set encoder is a natural representation and how it differs from a sequence model. You will derive Deep Sets, scaled dot-product attention, multi-head attention, inducing-point attention (ISAB), pooling by multi-head attention (PMA), and mask-aware observation pooling. We define permutation invariance and equivariance, describe time and provenance tokenization, and derive normal-normal partial pooling for tiny plots. Six labs implement these ideas, including permutation checks and a closed-form shrinkage reference. These are generic exercises: the repository’s HALO encoder files remain stubs, and no model result for real farm observations is claimed.

## Prerequisites

A linear projection multiplies an input feature vector by a learned matrix and adds a bias. Softmax turns logits into nonnegative weights that sum to one along a chosen axis. Broadcasting applies a dimension consistently across a tensor, but can also create silent shape errors. Write down the intended axes for each equation before implementing a batched attention block.

Read Chapter 18 for conditional density models and Chapter 6 for uncertainty. An observation token represents a typed record, not just a floating-point number. At minimum it can contain a value, standard uncertainty, modality, time, unit, and provenance. Some features may be unavailable; an explicit mask represents that absence. A set has no intrinsic order, though time itself is meaningful and should be encoded as data rather than inferred from array position.

Matrices use batch $B$, number of observations $N$, embedding width $D$, number of attention heads $H$, and per-head width $d_k=D/H$. A tensor shape is part of the contract: an implementation can return plausible values while mixing batch, observation, and feature axes incorrectly.

## Labs in this chapter

- **Lab 19.1 — Scaled dot-product attention (NumPy).** Implement a stable softmax with the $1/\sqrt{d_k}$ scale; test analytic output and convexity.
- **Lab 19.2 — Multi-head self-attention (Torch CPU).** Project a set to queries, keys, and values, combine heads, and verify permutation equivariance plus invariant masked-mean pooling.
- **Lab 19.3 — Induced set attention.** Let a small set of learned inducing vectors summarize a larger observation set; test shapes, permutation equivariance, and complexity behavior.
- **Lab 19.4 — Pooling by multi-head attention.** Use learned seed queries to produce a fixed number of pooled summaries; verify invariance to input ordering.
- **Lab 19.5 — Observation tokenizer and masking.** Encode value, sigma, modality, time, and provenance; apply observation dropout while preserving a valid mask-aware aggregate.
- **Lab 19.6 — Hierarchical partial pooling.** Derive normal-normal shrinkage and test each plot posterior against its closed form.

Each lab README supplies complete function signatures, shapes, steps, three graded hints, run commands, test explanations, pitfalls, extensions, and a conceptual link to the exact stub seam. Lab 19.2 is isolated in a CPU PyTorch environment; the core application does not acquire a mandatory Torch dependency from that exercise.

## Chapter in brief

A set encoder handles a variable number of unordered observations while preserving information carried by their values, uncertainties, modalities, timestamps, and provenance. Deep Sets provide a simple invariant baseline; self-attention is permutation equivariant; symmetric pooling or fixed seed queries produce invariant plot summaries. ISAB uses inducing vectors to reduce pairwise interaction cost, and PMA maps a set to fixed-size outputs. Masks prevent missing values and padded positions from contaminating results. Hierarchical partial pooling can stabilize sparse plot estimates by sharing evidence across groups, but depends on defensible exchangeability. The six labs test these contracts on generic synthetic arrays, not farm observations or HALO internals. The primary evaluation question is whether the representation improves calibrated inference or decisions on independent seasons and fields, not whether a larger network can fit a synthetic training set. A useful benchmark also compares robustness under realistic modality and sensor outages. It reports how performance changes with evidence count, which modalities are present, and whether the input belongs to a held-out season or farm. Architecture choice should be made against simpler invariant and hierarchical baselines under the same data split, tuning budget, and calibration protocol. A set encoder is useful when those measured comparisons show it preserves interactions that matter for the declared prediction or decision task.

## Why observations form a set

A useful data structure preserves observation identity and ordering metadata even when the encoder is permutation invariant. Reordering rows should not alter the computed set-level prediction; however, converting raw records to tensors should not discard their timestamps or source IDs. Keep the original records available for audit and use an explicit token index map to trace an embedding back to its source.

Suppose a plot has three moisture observations, two weather summaries, one soil report, and no canopy image. A fixed vector schema can represent missing slots, but becomes brittle as modalities and counts change. A sequence model can accept variable length but may assign meaning to an arbitrary storage order. A permutation-invariant set encoder maps the same observations to the same plot representation regardless of row order, while still allowing time, modality, and provenance to affect the representation.

Permutation invariance is not a demand to discard time. If two readings occur at different dates, their timestamps are features. The set representation should be unchanged when the records are re-ordered, but the model can distinguish the records because their encoded times differ. This is similar to a database table: row ordering should not change the meaning, while column values remain meaningful.

## Deep Sets

A canonical set function has the form $f(X)=\rho(\sum_{x\in X}\phi(x))$, where $\phi$ maps each element to an embedding and $\rho$ maps the pooled embedding to an output. The sum is permutation invariant because addition commutes. Under suitable conditions and bounded set sizes, this form can represent broad classes of invariant functions. Mean pooling controls sensitivity to set size; sum pooling retains count information; max pooling captures strongest evidence but discards multiplicity. These reductions make different assumptions and can be combined with an explicit count feature.

For a farm plot, $φ$ can map a measurement token into a common embedding, and the pooling operation aggregates evidence. A missing observation is not a zero-valued token: zero may be physically meaningful. Use a mask and exclude absent tokens from the aggregation. Include observation count or a missingness feature when the pattern of missingness carries information, while preventing the model from confusing “not measured” with a measured zero.

## Attention mathematics

Given query matrix $Q$, key matrix $K$, and value matrix $V$, scaled dot-product attention is

$$\operatorname{Attention}(Q,K,V)=\operatorname{softmax}\left(\frac{QK^\top}{\sqrt{d_k}}+M\right)V,$$

where $M$ is a mask with $-\infty$ at forbidden key positions. Each query forms a weighted combination of values. Scaling by $\sqrt{d_k}$ controls score magnitude as dimension changes; without it, the softmax can become sharply saturated and gradients small. Subtracting the maximum score before exponentiation is a numerically stable softmax implementation. An all-masked row is invalid and should be handled explicitly rather than allowed to produce NaNs.

Multi-head attention applies separate learned projections, splits the embedding into $H$ subspaces, computes attention in each head, concatenates, and projects back. One head can attend to recent observations, another to a modality pattern, but that interpretation is a hypothesis until examined. Attention weights are not automatically causal explanations or reliable feature importance.

Self-attention without positional encoding is permutation equivariant: permuting input observations permutes output rows in the same way. A symmetric pooling operation after self-attention can make a plot-level output invariant. Cross-attention with fixed learned queries (PMA) maps a variable number of inputs into a fixed number of seeds, providing invariant pooled summaries when the input-key/value set is permuted.

Dense attention over $N$ tokens has an $O(N^2D)$ pairwise score cost and an $O(ND^2)$ projection cost, with activation memory proportional to $N^2$. For small plot histories this may be manageable; for long sensor streams or high-resolution imagery it can be expensive. Token aggregation, windows, or inducing points reduce interactions but may lose fine relationships.

## ISAB and PMA

The Set Transformer’s Induced Set Attention Block uses $M$ learned inducing vectors. First the inducing vectors attend to all $N$ observations; then observations attend to the induced representation. Pairwise attention cost becomes approximately $O(NMD)$ rather than $O(N^2D)$ when $M\ll N$. The inducing vectors are learned summaries, not observed farm entities. Their number is a capacity and compute choice; they should not be presented as physical zones unless separately calibrated.

Pooling by Multi-head Attention uses a set of learned seed vectors as queries over encoded observations. The output has fixed shape `(B, n_seeds, D)` independent of observation count. One seed can support multiple downstream heads or represent multiple latent summaries. The seeds do not guarantee meaningful clustering; a downstream task and validation are needed to interpret them.

ISAB and PMA depend on correct padding masks. Padded positions must not contribute to attention logits or pooled outputs. An all-padding set is an edge case: return a defined empty representation with a missingness flag, or reject it at the service boundary. Never use a fabricated zero token to make tensor shapes convenient without a mask.

## Tokenization of mixed evidence

A scalar measurement can be embedded from normalized value, uncertainty, modality embedding, time encoding, unit identity, and provenance identity. A token may also include quality flags, depth, sensor location, or calibration version. Continuous time can be represented with sinusoidal frequencies, learned embeddings over a bounded date range, or a relative time difference. Periodic encodings can help represent seasonal cycles but alias dates separated by a period; include year or season context when that distinction matters.

Uncertainty $σ$ should be represented in a documented scale, often after a logarithm with a valid positive floor if the measurement model justifies it. A larger sigma can tell the model that a value is less precise, but learned behavior must be evaluated; adding sigma as a feature does not enforce Bayesian weighting. Normalize values using training-set statistics only and retain original units and provenance for display and audit.

Modality embeddings can identify soil laboratory results, water analysis, weather provider values, sensor data, or image-derived estimates. Provenance embeddings can distinguish measured, imported, estimated, model-predicted, and missing categories. They do not upgrade source quality: an embedding of `MEASURED` is not a guarantee of measurement validity. Input schemas should preserve source metadata and the user-facing UI should retain the original distinction.

Observation masking or token dropout randomly removes selected observations during training to teach robustness to sparse input sets. The masking distribution is a curriculum choice. If all tokens can be dropped, the model must have a defined empty-set path. Evaluation should report performance by mask level and modality; random independent dropout does not simulate every realistic pattern, such as all soil measurements missing or a sensor failing for an entire month. The project labels this research extension E5.6; see Chapter 20 and the relevant specification before implementing it.

## Hierarchical partial pooling

Plots within a property share climate, management, and infrastructure while differing in soil and local conditions. A hierarchical model can represent a plot parameter $\theta_j\sim\mathcal{N}(\mu,\tau^2)$ with observation $y_j|\theta_j\sim\mathcal{N}(\theta_j,\sigma_j^2)$. The posterior mean is a precision-weighted average:

$$\mathbb{E}[\theta_j|y_j]=\frac{\mu/\tau^2+y_j/\sigma_j^2}{1/\tau^2+1/\sigma_j^2},\qquad \operatorname{Var}(\theta_j|y_j)=\left(1/\tau^2+1/\sigma_j^2\right)^{-1}.$$

If observation uncertainty is large, the plot estimate shrinks toward the regional mean. If measurement precision is high, it stays close to the plot evidence. This is partial pooling: plots share information without being forced identical or estimated fully independently. For tiny sample sizes, shrinkage can stabilize estimates, but the hyperparameters and exchangeability assumption must be justified. Plots with different irrigation, soil type, or management may not be exchangeable under one common prior.

The closed-form normal-normal result is a teaching reference. Real farm parameters may be bounded, skewed, correlated, or generated by a nonlinear simulator. The formula does not prove that a common regional mean is appropriate. Compare generic, regional, farm, and plot levels with evidence and uncertainty, and preserve the calibration history rather than overwriting a generic value with an unreviewed estimate.

## Alternatives and trade-offs

| Encoder | Advantage | Limitation | Appropriate use |
|---|---|---|---|
| Fixed-schema MLP | Simple and fast | Brittle with variable counts and missing fields | Stable complete observation schema |
| Deep Sets | Invariant and linear in set size | Simple pooling can miss pairwise structure | Small unordered observation collections |
| Set Transformer | Models interactions among tokens | Quadratic cost in dense attention | Moderate sets where relationships matter |
| ISAB | Lower attention cost with inducing points | Approximation depends on inducing capacity | Larger sets with compute limits |
| Recurrent sequence model | Captures ordered histories | Order and missing time steps require careful semantics | Dense chronological sensor streams |
| Hierarchical model | Shares evidence across plots | Requires justified group structure and priors | Small plot samples within a farm hierarchy |

Architecture should follow the data-generating structure. A variable-sized set does not automatically require a transformer. If measurements are a short time series, a temporal state-space model may be clearer. If plot exchangeability is questionable, use covariates or group-specific structure rather than forcing a shared prior. Simpler baselines help determine whether attention contributes measurable value.

## Limitations and unresolved questions

An embedding can make heterogeneous records computationally compatible without making their measurement models scientifically compatible. A sensor’s sigma may refer to repeatability, while a laboratory interval may include sampling variance. Normalize semantics before combining them. If uncertainty definitions differ, retain a type field or separate encoder path instead of treating equal numeric sigma values as equivalent.

The HALO encoder and tokenizer files are stubs and are not implemented by this chapter. The six labs establish toy tensor behavior only. No evidence currently establishes that a set encoder improves posterior accuracy, robustness, or agronomic decisions for the pilot property. Small datasets pose a particular overfitting risk: the number of tokens is not the number of independent farms or seasons.

Permutation tests should include masks, ties in timestamps, and modality-specific ordering. A model can pass an invariance test while ignoring useful features. Attention masks can leak if padding indicators are encoded as values. Dropout schedules can create unrealistic missingness. These are research design questions requiring blocked evaluation, not just shape tests.

## Build-yourself labs

Run each lab independently before combining modules. Fix the random generator in stochastic tests, validate exact shapes, and include edge cases with one token, no valid tokens, and a mask that excludes every input. The intended empty-set policy must be explicit: reject it, or return a learned null embedding plus a missingness flag. Silent NaN output is never an acceptable policy.

For NumPy attention, derive the weights and check the analytic toy result. For Torch multi-head attention, compare outputs before and after permuting input order; the row outputs should permute consistently, and masked mean pooling should remain invariant. ISAB should accept a variable number of observations while preserving output shape. PMA should produce a fixed number of seeds. Tokenizer tests should show that masked observations do not affect the pooled output and that time/provenance embeddings are deterministic. The partial-pooling exercise compares every posterior mean and variance with the formula above.

The lab checkers validate public behavior against private references and deliberate mutants. CPU Torch requirements are documented separately so they do not become core Farm Twin dependencies. None of the lab code is written into `farm_twin/halo/`. Review each README for exact signatures, run instructions, expected results, and the precise conceptual connection to the repository stubs.

## Common mistakes

When testing permutation behavior, apply the same permutation to every field of an observation record. Permuting values while leaving modalities, dates, or masks fixed changes the data rather than its order. For equivariant outputs, inverse-permute the result before comparing elementwise; invariant pooled outputs can be compared directly.

- Assuming a set’s row order is meaningful when the data contract says it is not.
- Removing timestamps to obtain permutation invariance.
- Calling self-attention invariant instead of equivariant before pooling.
- Omitting the square-root score scale or stable softmax subtraction.
- Allowing padding or a fully masked row to produce a NaN.
- Treating attention weights as causal explanations.
- Encoding a measured zero and a missing value identically.
- Applying observation dropout that never matches realistic failure patterns.
- Treating inducing points or PMA seeds as interpretable farm zones.
- Shrinking plots toward one regional mean without checking exchangeability.

A subtle error is splitting data into train and test at the token level. Multiple observations from the same plot-season share latent conditions. Hold out the field or season unit that matches deployment, and ensure that preprocessing statistics are fit on the training partition. More tokens do not create more independent validation cases.

## Key takeaways

The architecture is part of a larger observation contract. The token encoder, set operator, hierarchy, uncertainty model, and downstream posterior estimator should each be tested separately and then integrated. An error in provenance or mask handling can invalidate an otherwise correct attention equation.

- Farm evidence is naturally a variable-sized set when modality and observation count vary.
- Deep Sets, attention, ISAB, and PMA provide invariant or equivariant set-processing patterns with different costs.
- Self-attention is permutation equivariant; symmetric pooling creates an invariant plot summary.
- Value, uncertainty, modality, time, units, quality, and provenance can be encoded without conflating missingness with zero.
- Mask-aware pooling and realistic masking curricula are required for sparse observations.
- Hierarchical shrinkage shares information across plots but depends on defensible exchangeability assumptions.
- The HALO modules remain stubs; toy labs are not farm-model validation.

A useful architecture should preserve the structure of the evidence and remain testable under reordered, missing, and low-count inputs. Only held-out, relevant evaluation can establish whether the extra model capacity helps.

## Study questions

1. Why is an unordered set a useful representation for mixed farm observations?
2. What is the difference between permutation invariance and equivariance?
3. Derive the scaled dot-product attention equation and explain the scale term.
4. How does ISAB reduce attention complexity?
5. What shape does PMA return, and why is it independent of input set size?
6. Why should timestamp be an explicit token feature rather than implicit row order?
7. How should missing observations be masked?
8. Derive the normal-normal posterior mean and variance.
9. When can hierarchical partial pooling be inappropriate?
10. Why does a large number of image tokens not imply a large independent sample size?

Answers appear in Appendix E2. Chapter 20 is the file-by-file HALO coding guide; this chapter supplies the general set-architecture foundations.

## Source notes

The generated signature inventory is the mechanical source of truth for parameter names and annotations in the next chapter. Tensor shapes and conceptual contracts are explanatory additions; they should be checked against the intended design and not mistaken for stub metadata.

The AST signature collector reads the stub directory without changing it. Exact function and method signatures are presented in the file-by-file guide in Chapter 20. The source path alone is not proof that a module is executable; tests and status levels determine its current maturity.

Repository stubs for multi-head attention, induced attention, PMA, and context encoding are in `farm_twin/halo/encoder.py`; observation and hierarchy interfaces are inventoried by `tools/book_halo_sigs.py`. They are not implemented here. Lab 19.1 is in `docs/book/labs/lab19_1_scaled_attention/`; other lab contracts will be linked from the chapter and Appendix H when completed.

The Deep Sets and Set Transformer methods are established literature; a verified reading list will be provided in Appendix F. E5.6 masking and the hierarchy design should be checked against the project’s specification before implementation. No field experiment or validation metric is reported in this chapter.

## Further reading

When reviewing set architectures, compare computational cost at the actual token counts and hidden dimensions expected in a farm workflow. The asymptotic cost can hide projection overhead for small sets. Measure latency and memory on the intended CPU path, then compare to a simpler Deep Sets baseline under the same folds and feature schema.

Study Deep Sets and Set Transformer papers from their primary publication sources, then inspect the project’s generated HALO signature inventory. Derive the attention and partial-pooling equations independently and implement the lab tests before opening any private reference. Compare a Deep Sets baseline with an attention model under the same season/field-blocked split and data budget.

For farm data, design observation tokens only after agreeing on units, acquisition times, uncertainty semantics, and provenance. Test empty sets and realistic missingness patterns, then preserve warnings and evidence in downstream outputs. A transformer does not make an unvalidated sensor feature reliable; it only learns from the representation it receives.

## Implementation and evaluation protocol

Begin with a typed observation table and write down one row’s meaning before choosing a neural architecture. A row should retain its source identifier and acquisition time. Numeric values need units and a declared transformation; uncertainty must describe the uncertainty of that value rather than a model confidence score with unclear semantics. A mask should describe whether the observation exists and passed the ingestion rules. Quality flags and provenance labels should remain available to audit even if compact embeddings are supplied to a neural model.

Use a canonical schema version for the token encoder. The schema version should identify feature ordering, category vocabularies, time origin, scaling statistics, and missing-value policy. Fit continuous-feature scaling on training groups only. Store those statistics with the model artifact. A future observation with an unseen category should map to an explicit unknown category and trigger a recorded quality event; silently clipping its numeric code to the last known category creates a false equivalence.

The architecture tests can be layered. First test local transformations: a permutation of records must permute per-record outputs in the same way, and masked padded records must not change valid outputs. Then test pooling: permuting rows must leave the plot summary fixed. Finally test the downstream quantity under a deterministic fixture and check that its output is finite and has the declared shape. These properties are necessary but do not test whether the model is scientifically useful.

| Layer | Contract | Example failure to detect |
|---|---|---|
| Tokenizer | Feature dimensions and units are stable | sigma is treated as variance or transformed with the wrong logarithm |
| Attention block | Row permutation permutes row outputs | Batch and token axes are transposed |
| Pooler | Row permutation leaves summary unchanged | Pooler depends on input order |
| Mask logic | Invalid tokens contribute exactly zero | A large padded sentinel dominates a mean |
| Hierarchy | Group identities and uncertainty are retained | Independent plot estimates erase shared evidence |
| Evaluator | Test groups are independent of training groups | Adjacent dates from one season leak across folds |

### Complexity in practice

For batch size $B$, $N$ tokens, embedding width $D$ and $H$ heads, dense self-attention computes an $N$ by $N$ score matrix for every head and batch element. Its score and value aggregation costs scale approximately as $O(BN^2D)$, in addition to linear projection cost. ISAB replaces the token-to-token score matrix with interactions through $M$ inducing points; its attention interaction cost is approximately $O(BNMD)$, but it also adds projections and a second attention pass. When $N$ is small, that overhead can outweigh the asymptotic advantage. Measure both runtime and memory at representative observation counts rather than assuming the inducing-point version is faster.

PMA creates $S$ output queries and compares each with $N$ tokens, with interaction work approximately $O(BSND)$. $S$ is the number of learned summary slots and is independent of $N$. It does not mean the model has discovered $S$ scientifically distinct latent factors. Each seed’s role is learned from the training objective, and the resulting slots may be redundant. Inspect slot stability across seeds and folds before assigning an interpretation.

### Masking and missingness

Padding and missing data are related but different. Padding is a batching device and must never affect the result. A missing measurement is a property of the farm record and may itself carry information: for instance, an unavailable laboratory assay can be associated with a particular acquisition workflow. Represent missingness explicitly when scientifically justified, while ensuring the model cannot mistake a padding sentinel for a physical measurement. Record the reason for missingness when known and do not replace an unobserved value with zero unless zero is a meaningful measured quantity and the mask is retained.

Attention masks should be applied to logits before softmax, using a value that makes invalid-token probability numerically zero. Every pooled set must have an explicit empty-set policy. It can return a learned empty summary, a separate missing-output state, or reject the input. The choice belongs in the interface and tests; dividing by a count of zero is not an acceptable implicit policy. Mixed precision can make very negative logits and exponentials behave differently, so test numerical stability under the actual compute dtype.

Observation dropout can encourage robustness, but it changes the training distribution. A masking schedule should not remove all evidence for a target whose inference depends on that evidence, and should reflect realistic outages rather than arbitrary row deletion alone. For evaluation, stratify performance by number of observations, modality coverage, and missingness pattern. A model that performs well on the average mask can still fail when all soil evidence or all weather evidence is absent.

### Hierarchical pooling diagnostics

Normal-normal shrinkage is a useful analytic sanity case, not a general substitute for a hierarchical model. If group means are exchangeable around a common mean with known variances, each group posterior is a precision-weighted combination of the shared prior and its observations. The amount of shrinkage depends on observation noise and group sample size. With a high-variance group observation, the posterior should move less than a low-variance observation. Lab 19.6 derives that contrast with a fixed prior.

In real applications the group-level mean and variance are usually uncertain. A fully Bayesian hierarchy integrates over that uncertainty; empirical Bayes estimates hyperparameters and can understate uncertainty when there are few groups. Plot size and observation density may differ systematically, so exchangeability should be checked rather than presumed. Report group-level residuals and calibration, compare independent and pooled baselines, and evaluate held-out plots or farms according to the intended deployment claim.

When a group is very small or has no direct measurements, partial pooling can yield a finite estimate from the population distribution. That estimate is still a model prediction, not a measurement. It must retain its uncertainty, the population from which information was shared, and the provenance of the source data. If plots differ in soil, management, or climate in ways absent from the hierarchy, the borrowed estimate may be precise and wrong.

### Recommended comparison matrix

| Candidate | Reason to include | Question it answers |
|---|---|---|
| Mean or metadata-only baseline | Minimal reference | Does evidence add predictive information? |
| Deep Sets | Simple invariant model | Is attention needed at all? |
| Self-attention plus symmetric pool | Flexible interactions | Do pairwise token interactions help? |
| ISAB | Large-set alternative | Does lower asymptotic interaction cost matter at actual $N$? |
| PMA with multiple seeds | Structured summaries | Are several learned summaries useful and stable? |
| Hierarchical linear or Bayesian baseline | Explicit sharing | Does neural pooling outperform a transparent hierarchy? |

Keep data splits, tuning budget, preprocessing, and target transformations consistent across this matrix. Select thresholds and intervals on training/validation groups and reserve final season or farm blocks for a one-time evaluation. If multiple seeds are used, report their variation; do not select the most favorable seed and present it as typical. Report both predictive scores and calibration diagnostics, plus coverage by evidence availability. For a decision system, downstream regret or utility under the same decision constraints may be more informative than an embedding visualization.

### Reproducibility record

A reusable set model artifact should record the input schema hash, preprocessing version, feature names and units, vocabulary, training split identifiers, code commit, dependency lock, model weights hash, random seeds, and evaluation protocol. Record the observation inclusion policy and any minimum evidence requirements. At inference time, persist the raw evidence identifiers that contributed to a posterior or recommendation. These records make it possible to discover whether an apparent architecture improvement came from a data-schema change, leakage, or a genuine representation benefit. Also record the fitted scaling statistics, category-to-index mapping, temporal origin, numerical precision, and model-library version because each affects the actual mapping from input records to tensor values. For stochastic inference, retain the generator algorithm and seed, not just the seed integer. For benchmark runs, archive fold membership and the exact metric implementation. These details let another researcher reconstruct whether a reported gain came from a model change or from a different cohort, preprocessing rule, or evaluation convention.

The toy labs in this chapter do not use field data and do not establish crop, soil, or sensor validity. Their purpose is narrower: they make tensor shapes, invariances, masks, and shrinkage calculations executable and falsifiable before those components are connected to a scientific inference task.


