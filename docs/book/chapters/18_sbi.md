# 18 — Simulation-based inference and amortisation

## What you will learn

These distinctions help a researcher decide whether the computational setup answers the scientific question. An algorithm may be correct for a simulator and still be inappropriate for a field observation because the measurement process differs. Every claim should therefore name both the inferential method and the generative assumptions used to assess it.

This chapter introduces simulation-based inference (SBI): Bayesian inference when a simulator can generate data but its likelihood is unavailable or too expensive to evaluate. You will separate the forward problem—parameters produce a simulated observation—from the inverse problem—observations update beliefs about parameters. We compare neural posterior estimation (NPE), neural likelihood estimation (NLE), and neural ratio estimation (NRE); derive normalizing-flow change of variables and affine coupling; and distinguish amortized inference from per-dataset fitting. You will also learn the logic and limitations of flow matching and diffusion, derive simulation-based calibration (SBC) ranks, and use coverage, TARP, and fair CRPS to diagnose posterior estimators. Six labs build small generic components from scratch. None implements HALO; the repository’s HALO directory remains a stub skeleton, and all toy algorithms stay under `docs/book/labs/`.

## Prerequisites

A Gaussian distribution is described by a mean and covariance; for a multivariate normal, correlations matter alongside marginal variances. A density integrates to one over its support, while a likelihood treats observed data as fixed and varies the parameter. These roles are mathematically related but should not be confused when deriving a posterior or implementing a conditional density.

You need conditional probability, Bayes’ rule, vectors, matrix multiplication, gradients at an introductory level, and the likelihood-free methods from Chapter 6. Let $\theta$ denote model parameters with prior $p(\theta)$, let $x$ denote simulator data with sampling distribution $p(x|\theta)$, and let $x_o$ denote observed data. The posterior is $p(\theta|x_o)\propto p(x_o|\theta)p(\theta)$. SBI avoids evaluating the likelihood numerically; it does not eliminate the simulator, prior, or need to assess model adequacy.

The simulator must be defined well enough to sample from. Inputs, outputs, units, stochastic state, and parameter support need to be explicit. A learned density approximates the model implied by those choices. It does not repair an incorrect crop model, identify a parameter unsupported by observations, or create empirical evidence where no field outcomes exist.

## Labs in this chapter

The six labs are independent toy exercises. Each has a learner starter, focused pytest tests, graded hints, and an ignored private reference used only to check the contract. The tools prove that the starter fails, reference passes, and a deliberate mutant is rejected. NumPy labs are CPU-only and need no farm data.

- **Lab 18.1 — Change of variables.** Evaluate a one-dimensional affine transform’s inverse and log absolute determinant; check the density identity numerically.
- **Lab 18.2 — Affine coupling.** Implement a masked affine coupling transform and its inverse; verify round-trip reconstruction and log-determinant cancellation.
- **Lab 18.3 — Tiny conditional flow.** Fit a two-parameter conditional affine Gaussian density to a linear toy simulator using a reproducible train/validation split and evaluate conditional samples. This deliberately small NPE does not establish agricultural inference.
- **Lab 18.4 — SBC ranks.** Compute tie-safe rank statistics and histogram counts on simulated prior-predictive draws; a deliberately overconfident posterior should fail the test’s rank-uniformity diagnostic.
- **Lab 18.5 — TARP and coverage.** Estimate empirical 90% coverage and random-point distance ranks from posterior samples; report Monte Carlo uncertainty and avoid treating one small run as validation.
- **Lab 18.6 — Fair CRPS.** Estimate the sample-based fair continuous ranked probability score and check it against a hand-worked ensemble.

The exact inputs, output shapes, steps, run commands, expected properties, pitfalls, extension exercises, and conceptual HALO link are documented in each lab README and Appendix H’s index. Their references remain uncommitted and are not imported from `farm_twin/halo/`.

## Chapter in brief

The chapter keeps the distinction between algorithmic calibration and scientific validity central. Posterior rank diagnostics are evaluated under a stated prior and simulator; empirical farm validity requires independent measured outcomes. A release decision must therefore combine numerical diagnostics with transparent assumptions, supported-domain checks, and evidence that corresponds to the use case. The method labels alone do not describe a complete workflow; simulation design, preprocessing, stopping rules, and failure handling also contribute to the final posterior and must be recorded for reproducibility.


SBI estimates posterior distributions from simulations without directly evaluating an intractable likelihood. NPE, NLE, and NRE learn different statistical objects and lead to different inference costs. Normalizing flows use invertible transformations and Jacobian corrections to build flexible densities. Amortization can make repeated inference fast, but only across supported contexts. SBC, TARP, coverage, and CRPS provide complementary diagnostics under explicit assumptions. None validates a misspecified simulator against real farm outcomes. The six labs build generic numerical components and tests outside the HALO source tree; they establish coding contracts rather than agricultural accuracy.

## Forward simulation and inverse inference

The forward simulator samples $x\sim p(x|\theta)$ for a chosen parameter vector. The inverse problem combines the prior and observation to obtain a posterior. A likelihood is the density of the observed data conditional on parameters. “Likelihood-free” means that the procedure need not compute this density explicitly; it does not mean evidence-free, assumption-free, or free of model checking.

A simple toy simulator illustrates the distinction. Let $\theta=(\theta_1,\theta_2)$ and generate $x_1=\theta_1+\epsilon_1$, $x_2=\theta_1+\theta_2+\epsilon_2$ with independent zero-mean Gaussian noise. We can simulate $(x_1,x_2)$ for any parameter draw. The sensitivity patterns differ: both observations inform $\theta_1$, while only the second directly carries $\theta_2$. If noise is large or the two effects are confounded, posterior uncertainty remains broad. Thousands of simulations do not make an unidentifiable parameter identifiable without additional information.

In a farm application, $\theta$ could include uncertain crop or soil parameters and $x$ could include seasonal observations. The simulator may be expensive and discontinuous, and observations may be sparse, noisy, or available only at different times. A summary statistic can reduce dimension, but it also discards information. The summary must be chosen and evaluated for the inferential target, not merely because a neural network accepts a fixed vector.

## NPE, NLE, and NRE

Neural posterior estimation directly learns a conditional density $q_\phi(\theta|x)$ from simulated pairs. Sample $\theta$ from the prior, generate $x$, and train a conditional density estimator to maximize $\sum_i\log q_\phi(\theta_i|x_i)$. For a new observation, draw posterior samples quickly from $q_\phi(\theta|x_o)$. This is attractive when many future observations will be analyzed, because expensive simulation and training are amortized over those cases. Its accuracy depends on coverage of the training prior-predictive distribution and the conditional density family.

Neural likelihood estimation learns $q_\phi(x|\theta)$. At inference time, combine this estimated likelihood with the prior using an MCMC sampler or another posterior algorithm. NLE can target a single observation accurately through per-dataset posterior sampling, but inference cost remains at each dataset and an approximate likelihood can be miscalibrated in regions that affect the posterior.

Neural ratio estimation learns a ratio such as $r_\phi(x,\theta)\approx p(x|\theta)/p(x)$, often using a classifier trained to distinguish joint samples from independent parameter/data pairs. The prior times the ratio is proportional to the posterior. Ratio methods avoid normalized density estimates but require careful classifier calibration and sampling. The choice among NPE, NLE, and NRE depends on simulator cost, number of future observations, observation dimension, and available inference checks; there is no universally best method.

| Method | Learned object | Inference cost | Main benefit | Main risk |
|---|---|---|---|---|
| NPE | $q(\theta|x)$ | Low after training | Direct amortized sampling | Prior support and posterior extrapolation |
| NLE | $q(x|\theta)$ | MCMC per observation | Flexible likelihood model | Sampling and likelihood approximation |
| NRE | Likelihood-to-evidence ratio | Sampling/normalization step | Avoids normalized density | Classifier ratio calibration |
| ABC-SMC | Accepted parameter particles | Repeated simulator calls | Interpretable distance tolerance | Summary and tolerance dependence |

## Worked posterior check before neural inference

Before training a conditional density, use a toy model with a known posterior. Let $	heta\sim\mathcal{N}(0,1)$ and $x|	heta\sim\mathcal{N}(	heta,1)$. This is a conjugate Gaussian model, so the posterior mean is $rac{1}{2}x_o$ and its variance is $rac{1}{2}$. For $x_o=1$, the posterior is $\mathcal{N}(0.5,0.5)$, with standard deviation about 0.707. A central 90% interval is approximately $0.5\pm1.645(0.707)$, or $[-0.663,1.663]$. This analytic answer becomes a reference for simulation-based code even though the original motivation for SBI is an unavailable likelihood.

Generate training pairs by drawing prior values and simulating one observation. Fit a conditional density and query it at $x_o=1$. Compare its posterior sample mean, variance, quantiles, SBC rank histogram, and posterior predictive distribution against the analytic result. The number of simulations, density capacity, and optimization may change the approximation. A close mean with an incorrect variance is still a poor posterior; likewise a correct 90% interval can hide a skew or mode error. Report Monte Carlo uncertainty of each summary.

This toy check isolates inference implementation from agricultural simulator complexity. If a flow fails on a one-dimensional normal model, likely causes include incorrect Jacobian terms, optimization failure, bad scaling, or sample-generation errors. If it passes, that only verifies a restricted analytic case. It does not validate the two-parameter farm simulator, a new crop, or the real observation model. Progress from known posterior to nonlinear toy simulation, then to an independently tested scientific simulator, while preserving a separate validation claim at each level.

## Normalizing flows and change of variables

A normalizing flow transforms a simple base random variable $z$ with known density $p_Z(z)$ into $\theta=f_\phi(z;c)$, conditioned on context $c$ such as observed summaries. If $f$ is invertible and dimensions match, the change-of-variables rule gives

$$\log q_\phi(\theta|c)=\log p_Z(f_\phi^{-1}(\theta;c))+\log\left|\det\frac{\partial f_\phi^{-1}}{\partial\theta}\right|.$$

The determinant corrects for local volume expansion or contraction. Omitting it does not produce the transformed density. In one dimension, if $\theta=a z+b$ with $a>0$ and $z\sim\mathcal{N}(0,1)$, then $z=(\theta-b)/a$ and $q(\theta)=\phi(z)/a$. The log density subtracts $\log a$. For $a=2,b=1,\theta=3$, $z=1$ and $\log q(3)=\log\phi(1)-\log2$. This can be checked numerically against the analytic Gaussian density with mean 1 and standard deviation 2.

An affine coupling layer partitions a vector into fixed and transformed components. One partition passes through unchanged; a conditioner maps it to shift $t$ and log-scale $s$ for the other partition: $y_b=x_b$ and $y_a=x_a\odot\exp(s(x_b))+t(x_b)$. The inverse is explicit, and the log determinant is the sum of $s$ components. Alternating masks lets successive layers transform all dimensions. Masks, dimensions, finite scales, and inverse ordering are common implementation hazards.

Rational-quadratic spline flows replace a global affine transform with monotone piecewise rational-quadratic maps that can represent richer one-dimensional warps while retaining tractable inverse and log-Jacobian calculations. They require positive bin widths/heights, monotonic derivatives, boundary handling, and stable numerical formulas. They are a mature option for expressive density estimation, but their presence in a conceptual design does not imply the project’s HALO stubs implement them.

## Sequential inference and proposal correction

Sequential methods choose later simulator inputs based on earlier rounds. In sequential NPE, an initial proposal is often the prior; later proposals concentrate simulations around parameter values that plausibly explain the observed summary. This can save expensive simulator calls, but changes the proposal distribution. If the training loss is interpreted as though all parameters were sampled from the prior, posterior normalization can be wrong. The algorithm must either use a method with a justified proposal correction or target the desired posterior under assumptions that the method states explicitly.

A round-specific proposal distribution $r_r(\theta)$ determines which regions receive simulation budget. A mixture proposal can preserve support while focusing effort, but the mixture weight and density need to be known if they enter the correction. Truncating the proposal around early posterior samples can irreversibly exclude a mode. Multimodality is particularly important: a local mode found in one round can dominate later simulation and hide a distant but plausible explanation. Diagnostics should include prior-support coverage, proposal density, effective sample size, and simulation allocation across modes or parameter regions.

Sequential NLE and NRE use their own training and inference corrections. For NLE, an estimated likelihood can be combined with the prior for each dataset, so proposal sampling may mainly affect training coverage rather than the target density, provided likelihood training remains valid. NRE classifier construction determines the ratio being estimated. These details vary by algorithm and implementation; do not apply a correction formula from one method to another without deriving its target. A run manifest should identify algorithm variant, proposal schedule, loss, weighting, and stopping condition.

A sequential stopping rule should be declared before the final evaluation. Possible criteria include simulation budget, posterior change across rounds, held-out log score, or diagnostic stability. “The posterior stopped moving” is not enough if the diagnostics are insensitive to a missing mode. A fixed budget can be easier to reproduce, while adaptive stopping can save compute but adds another design choice. Save intermediate checkpoints so a failed worker does not silently restart with a different proposal or random stream.

## Prior support and parameterization

Parameters with physical bounds may be represented through transformations. For a parameter $	heta\in(a,b)$, a logistic map from an unconstrained $z$ is $	heta=a+(b-a)\operatorname{sigmoid}(z)$. The density on $	heta$ then includes the Jacobian of this map. If the network density is defined in transformed coordinates, posterior densities and credible intervals must be mapped back consistently. Numerical saturation near the bounds can also cause optimization difficulties and poor tail representation.

A log transform is appropriate for a strictly positive parameter when multiplicative scale is meaningful, but its prior changes under transformation unless the Jacobian is included. Uniformity in raw units differs from uniformity in log units. Thus a parameter transform is part of the prior specification, not a harmless numerical trick. The configuration should document support, units, transform, and prior density in the modeled coordinates.

Before simulation, inspect prior predictive outputs. If most draws produce physically impossible crop states, the prior is too broad or the simulator domain is not guarded. If the prior excludes plausible local behavior, no posterior method can recover it. A prior predictive summary should show valid-run fraction and relevant outputs across parameter ranges, with failures represented explicitly instead of dropped without accounting. Simulator failure can be informative about domain boundaries; treating every failure as missing-at-random may bias training.

For parameter identifiability, examine simulator sensitivity and posterior dependence. A two-parameter ridge can yield well-calibrated marginal intervals while individual parameters remain weakly constrained. Report posterior correlation, prior-to-posterior contraction, and predictive quantities relevant to decisions. Parameter recovery is not always the right objective when only a forecast or intervention value matters, but uncertainty in decisions must still be evaluated.

## Amortized versus per-dataset inference

Amortization pays a one-time simulation and training cost to make repeated inference cheap. If simulator cost is $C_s$, training cost is $C_t$, and each posterior query costs $C_q$, then $M$ queries cost approximately $C_t+M C_q$ instead of $M C_s$. The break-even query count under this simplified model is $M>C_t/(C_s-C_q)$ when $C_s>C_q$. This omits model-validation and maintenance costs, which are substantial in research practice.

Amortization is useful only when future observations resemble training contexts or have a justified correction strategy. A new field, crop, sensor modality, or weather regime may fall outside support. A range guard can detect some marginal extrapolation but not every joint distribution shift. A posterior network can remain numerically confident outside its training domain. The system should therefore preserve a fallback, monitor support, and display evidence limitations.

Per-dataset MCMC or sequential simulation-based methods spend computation for a particular observation. They can adapt effort to the current posterior and may be easier to diagnose in low-dimensional cases. Their cost can be high, and convergence diagnostics are still required. Comparing a single amortized model to MCMC requires the same target model, prior, likelihood/simulator, and evaluation cases.

## Flow matching and diffusion at a glance

Flow matching and diffusion remain active research options with implementation complexity that depends on path choice, noise schedule, solver, and parameterization. A fair comparison would hold the simulator budget, context inputs, validation tasks, and compute budget constant. Adding a generative architecture without those controlled comparisons is an architectural experiment, not demonstrated improvement.

Diffusion methods define a forward corruption process that gradually adds noise, then learn a reverse process that generates samples. They can represent complex distributions but require many denoising steps or acceleration strategies and careful likelihood/score treatment. Flow matching trains a vector field that transports samples along a chosen probability path; its objective regresses a conditional velocity field. It can yield continuous normalizing flows, but solving the ODE and evaluating densities introduces numerical choices.

These methods broaden the density-model design space. They do not automatically improve posterior calibration or fix simulator mismatch. A small farm dataset is not necessarily the right training set for a high-capacity generative model; simulation quantity can be large while the simulator’s structural error remains. In the Farm Twin, these are research alternatives to evaluate against a simpler baseline and diagnostic suite, not a claim of a deployed flow-matching or diffusion implementation.

## Posterior diagnostics

Simulation-based calibration tests an inference implementation under its assumed prior and generative model. For each replicate, draw $\theta^\star\sim p(\theta)$, simulate $x^\star\sim p(x|\theta^\star)$, obtain posterior samples $\theta^{(1:S)}\sim q(\theta|x^\star)$, and compute the rank of $\theta^\star$ among the posterior samples. Under calibrated inference and appropriate continuity/tie handling, ranks are discrete-uniform in $\{0,\ldots,S\}$ over repeated prior-predictive replicates. This tests computational calibration for the assumed model, not whether the assumed model represents a real farm. Talts et al. introduced SBC as an algorithm-validation approach; project interpretation must retain the prior-predictive scope. [Talts et al., 2018](https://arxiv.org/abs/1804.06788)

Coverage checks whether nominal credible regions contain ground truth at the expected rate over repeated simulations. A 90% interval should cover the simulated true parameter in roughly 90% of valid replicates, with binomial uncertainty. Marginal coverage can hide dependence, biased tails, or poor conditional coverage. Report interval width and subgroup behavior as well as coverage.

TARP (Tests of Accuracy with Random Points) uses random reference points and posterior sample distances to assess generative posterior accuracy without requiring a likelihood. It can complement SBC and coverage, but its implementation and reference-point distribution matter. None of these checks can prove validity outside the tested generative process. The TARP paper proposes sampling-based coverage evaluation for posterior estimators. [Hermans et al., 2023](https://arxiv.org/abs/2302.03026)

CRPS evaluates a predictive distribution against an observation. For posterior samples $X_1,\ldots,X_m$ and outcome $y$, the fair sample estimator is $\frac1m\sum_i|X_i-y|-\frac{1}{2m(m-1)}\sum_{i\ne j}|X_i-X_j|$ for $m>1$. Lower scores are better for the same target and scale. Fair CRPS corrects the finite-ensemble pair term; it does not cure a mismatched target, biased simulator, or unfair split. SBI benchmark studies emphasize that metric choice can change method comparisons. [Lueckmann et al., 2021](https://proceedings.mlr.press/v130/lueckmann21a.html)

## Choosing a diagnostic set

No diagnostic should be selected after looking for the one that makes a model appear successful. Before training, write down the target parameter or decision quantity, the data-generating experiment, the held-out unit, the failure modes that matter, and the pass/fail rule. A posterior intended for a new season needs season-blocked evaluation; a model intended to transfer between farms needs farm-blocked evidence as well. The replicate unit in the uncertainty calculation must match the holdout unit. Daily rows from one season share weather and management and cannot be counted as independent seasons.

For simulation-based calibration, inspect ranks for each parameter as well as a multivariate diagnostic. A U-shaped histogram suggests posterior draws may be too concentrated relative to the truth; a central peak suggests overdispersion; a slope can suggest bias. These patterns are clues, not unique diagnoses. Rank bins should be chosen before viewing results, and uncertainty in histogram counts should be shown. If parameters are strongly correlated, marginal ranks can hide dependence errors, so pairwise or derived-quantity checks may be needed. Exact ties need a declared rule because discrete or rounded simulator outputs violate the no-ties assumption behind simple ranks.

Coverage also has a finite-sample error. If a nominal 90% interval covers 90 of 100 independent evaluation cases, the plug-in standard error under a binomial approximation is $\sqrt{0.9(1-0.9)/100}=0.03$. A rough two-standard-error band is therefore about 84% to 96%; it is not meaningful to call 89% coverage a failure and 90% a pass on that sample without a predeclared threshold and interval method. The interval width matters too. A method can attain high coverage by returning very broad intervals, so report coverage and sharpness together, and state whether coverage is marginal or conditioned on a subgroup.

TARP introduces random reference points and measures relative distances, which can expose calibration behavior that a one-dimensional rank histogram does not capture. Its outcome depends on the posterior sample quality, reference distribution, distance scale, dimensionality, and replicate count. Proper predictive scores such as fair CRPS assess the predictive distribution against outcomes and can rank methods with different sharpness, but scores depend on the target scale and do not say which parameter is wrong. The diagnostic suite should therefore combine calibration, predictive adequacy, and domain support checks rather than collapse them into a single score.

| Symptom | First checks | What it does not establish |
|---|---|---|
| U-shaped SBC ranks | posterior variance, sampler mixing, omitted posterior tails | that the simulator matches field data |
| Sloped SBC ranks | parameter transforms, bias, prior support, tie handling | a unique cause without targeted tests |
| Good marginal coverage but poor decisions | dependence, tail loss, decision utility | that intervals are useful for every subgroup |
| Good average CRPS with a bad drought slice | subgroup counts, season blocking, tail scores | acceptable behavior in the rare regime |
| TARP failure with acceptable SBC | reference-point construction and distance scaling | that either metric alone is universally superior |

The evaluation report should include the prior and simulator version, sample-generation seed policy, number of independent replicates, posterior draw count, interval construction, diagnostic definitions, binning choices, and uncertainty method. Keep results for each season block available instead of publishing only the aggregate. If an estimator fails a diagnostic, distinguish a code defect from sampling noise, inadequate training coverage, or model misspecification using targeted experiments. A failed gate should lead to a recorded limitation or a specific correction, not a silently changed tolerance.

## Misspecification and agricultural limits

SBI learns the posterior implied by the simulator and prior. If the simulator omits a process, the posterior can be sharply concentrated around parameters that compensate for the missing process. This is simulator misspecification. A network may fit simulated pairs perfectly yet produce a biased answer for the real observation. Model discrepancy, parameter non-identifiability, measurement error, and distribution shift should be considered explicitly.

For a farm, measurements are often sparse, correlated, uncertain, and delayed. A season summary can conceal daily timing; soil reports may refer to different depths; remote-sensing values may be mixed pixels. A conditional density model needs a well-defined observation operator and provenance-aware inputs. Missing observations must be masked or modeled according to the contract, not filled with zero without justification. The project’s small pilot geometry and incomplete field outcomes constrain what can be validated.

Posterior narrowness is not a measure of truth. Priors, simulator assumptions, summary selection, and a powerful density estimator can all yield a narrow distribution. Posterior predictive checks and discrepancy analysis ask whether simulated observations resemble relevant features of the observed data. Even a good predictive fit does not uniquely identify parameters when several parameter combinations produce similar outcomes.

## Posterior predictive checking and failure analysis

After obtaining posterior draws, generate replicated observations $x^{rep}\sim p(x|	heta^{(s)})$ and compare selected summaries with the observed data. Choose discrepancies that connect to the scientific question: seasonal water use, timing of canopy development, yield distribution, or frequency of a specified stress event. A posterior predictive interval that is too wide may be operationally useless; one that is narrow but misses observed structure indicates either inference error or model mismatch. Plot the observed summary beside replicated distributions rather than presenting only a scalar goodness-of-fit score.

Posterior predictive checks can be conservative because the observed data helped shape the posterior. A flexible model can reproduce a statistic used in training while failing on a feature it did not represent. Reserve diagnostic summaries that are not directly optimized when possible, and check temporal patterns rather than only season totals. For time-series farm observations, compare both aggregate statistics and residual sequence behavior; serial structure can reveal a missing process even when mean error is small.

When a diagnostic fails, separate four possible causes. First, the simulator may not represent the observation process: for example, a field moisture sensor averages a local volume while the model state represents a root-zone layer. Second, the inference algorithm may be inaccurate, which a known-posterior or SBC test can reveal. Third, the data may fall outside the prior predictive range, indicating support failure. Fourth, the simulator itself may be misspecified for the real farm. These causes require different remedies and cannot be collapsed into “train longer.”

Model comparison should use the same prior-predictive replicates or held-out observations, the same scoring rule, and a predeclared decision. A more expressive flow may achieve a better training objective while worsening calibration. A simpler Gaussian approximation can be preferable if its errors are stable, interpretable, and small relative to decision sensitivity. Report compute and simulation budgets so an apparent accuracy gain is not hiding a much larger data-generation expense.

For the agricultural twin, posterior samples might be propagated through a crop simulation to estimate yield or water outcomes. This creates a second uncertainty propagation step: posterior uncertainty in parameters combines with weather variability, measurement error, and model discrepancy. A distribution of simulated yield is conditional on those modeled sources. It does not automatically include price uncertainty, intervention compliance, structural error, or unobserved farm heterogeneity. Label the resulting quantity and its included sources precisely.

## Alternatives and trade-offs

| Method | Strength | Weakness | When it may win |
|---|---|---|---|
| MCMC/HMC with tractable likelihood | Established convergence tools | Requires differentiable/evaluable likelihood | Small models with a trusted likelihood |
| ABC / ABC-SMC | Simulator-only and conceptually transparent | Summary and tolerance bias | Low-dimensional summaries and modest simulator cost |
| Variational inference | Fast optimization and compact approximation | Often under-dispersed | Repeated approximate inference with diagnostics |
| Ensemble inversion | Derivative-free, parallel forward runs | Ensemble collapse and parameter coupling | Moderate-dimensional calibration problems |
| NPE with flows | Fast amortized posterior samples | Support, calibration, and capacity risk | Many similar future observations |
| NLE/NRE | Flexible likelihood or ratio routes | Per-case sampling and calibration | When posterior direct modeling is difficult |

Method selection should compare against simpler inference on the same simulator and evaluation design. An expressive flow is justified by better calibrated inference or useful computational trade-offs, not architecture novelty. If the simulator is expensive, a validated emulator may reduce cost, but emulator error and fallback must be included in the inference diagnostic.

## Limitations and unresolved questions

The research decision still requires a specified observation representation, parameter prior, measurement-error model, and outcome cohort. These are not interchangeable engineering details. If posterior inference uses summaries, their information loss should be measured; if the summary is learned, its training procedure must be included in the simulator-based evaluation.

The chapter’s toy examples and labs validate mathematical contracts only. They do not validate an SBI posterior for agricultural measurements. The HALO files are stubs; no normalizing-flow inference implementation or posterior calibration result is claimed here. Exact compute requirements depend on the simulator, flow family, context dimension, hardware, and number of posterior queries. No unmeasured benchmark is supplied.

SBC can pass for a wrong scientific model if the inference algorithm correctly targets that model. TARP, coverage, and CRPS each address different aspects and must be interpreted together. The relationship between observed farm data and simulator outputs still requires field-specific measurement models and validation evidence. A default prior is not a neutral assumption; it defines the training distribution and can exclude plausible reality.

## Build-yourself labs

The lab README includes a full function signature and input/output shape, a numbered plan, three graduated hints, exact test commands, and an explanation of assertions. A toy implementation should be completed in a separate learner environment. Use the project’s installed environment only if it is compatible with the optional lab dependencies and the core Python version.

Read each lab README for full signatures, array shapes, step sequence, three graded hints, exact PowerShell commands, expected properties, extension tasks, and the relevant conceptual HALO signature. Labs are intentionally small enough to run on CPU in a separate environment. The tests must fail on the starter, pass on the ignored private reference, and catch a deliberate mutant. Do not copy private reference files into your solution or import code from the HALO skeleton.

Start with Lab 18.1 to verify the density correction in a one-dimensional affine transform. Then implement and invert one coupling layer before fitting a conditional flow. Diagnostic labs should be run on both calibrated and deliberately miscalibrated toy estimators. Plot histograms and report replicate counts; a test’s tolerance is an engineering check, not a universal statistical threshold.

## Common mistakes

Also inspect posterior predictive simulations: draw parameters from the inferred posterior, simulate new observations, and compare scientifically meaningful features with the observed data. This check can reveal mismatch that rank diagnostics under the assumed model cannot. It is still not sufficient alone, because multiple models can reproduce the same coarse summary.

- Treating likelihood-free inference as assumption-free inference.
- Omitting the Jacobian determinant in a flow density.
- Confusing NPE, NLE, and NRE learned objects.
- Calling repeated simulator draws field validation.
- Testing SBC on samples that were not generated from the stated prior predictive.
- Reporting coverage without Monte Carlo uncertainty or interval width.
- Applying a scalar CRPS formula to multivariate outcomes without a stated construction.
- Assuming an amortized posterior remains valid for a new crop or sensor context.
- Treating a narrow posterior as proof of identifiability or model truth.
- Claiming a toy lab implements the project’s HALO modules.

Another error is validating only the training objective. A low negative log likelihood on held-out synthetic pairs does not guarantee calibrated posterior ranks, good tail coverage, robustness to masking, or accurate inference for an observed dataset outside the design distribution. Evaluate each property with a suitable diagnostic and state its scope.

## Key takeaways

Keep the intended usage narrow and explicit: which crops, observation modalities, parameter ranges, and decision time are represented. A good generic method may still fail under a novel sensor or region. Model cards, input range checks, and fallback policies should describe this support rather than implying universal transfer.

- SBI learns inference from simulator-generated pairs when likelihood evaluation is unavailable.
- NPE learns a posterior, NLE a likelihood, and NRE a likelihood-to-evidence ratio.
- Normalizing flows require an invertible transform and its log-Jacobian determinant.
- Amortized speed is useful only within a justified training and observation support.
- SBC, TARP, coverage, and proper scores test different aspects under explicit assumptions.
- A calibrated algorithm under a simulator does not prove the simulator matches a farm.
- HALO remains unimplemented; the six labs are generic teaching exercises outside `farm_twin/`.

The critical research question is not whether a neural posterior can be trained, but whether its assumptions, support, calibration, and decision consequences are adequately tested for the intended farm use. The answer remains conditional on future evidence.

## Study questions

1. Define the forward and inverse problems in SBI.
2. Which conditional density does NPE learn, and how does NLE differ?
3. Derive the log-density of a one-dimensional affine transformation.
4. Why is an affine coupling layer invertible with a tractable determinant?
5. When does amortized inference have a computational advantage?
6. What assumptions make SBC ranks uniform?
7. How do coverage, TARP, and fair CRPS differ?
8. How can SBI be calibrated under a misspecified simulator?
9. Why does simulation-only calibration not establish farm validity?
10. Which method would you choose if only one observation needs expensive inference, and why?

Answers appear in Appendix E2. Chapter 19 considers how to represent a variable-sized, mixed-modality set of observations as context for a posterior model.

## Source notes

Inline citations point to the original or benchmark papers that were verified for this chapter. The cited work supplies methodological context; it is not a result from the repository and does not support any claim about pilot farm accuracy. Project-specific claims point to the inspected specification or code path.

The project concept and method boundaries are documented in `docs/specs/` and the HALO specification. HALO source files remain stubs and are inventoried by `tools/book_halo_sigs.py`; no internal algorithm has been implemented. The lab contracts are original toy exercises under `docs/book/labs/`. No farm field posterior or new scientific benchmark is reported by this chapter.

Verified methodological references are linked inline: Papamakarios and Murray’s conditional density estimation work ([NeurIPS 2016](https://papers.neurips.cc/paper/2016/hash/6aca97005c68f1206823815f66102863-Abstract.html)), the SBC paper by Talts et al. ([arXiv:1804.06788](https://arxiv.org/abs/1804.06788)), the TARP paper ([arXiv:2302.03026](https://arxiv.org/abs/2302.03026)), and the SBI benchmark paper ([PMLR 2021](https://proceedings.mlr.press/v130/lueckmann21a.html)). These references establish general methods, not their validation in the Farm Twin.

## Further reading

To learn the methods deeply, derive the density ratio or change-of-variables expression by hand, then compare it with a reference library implementation on a toy problem. Trace one posterior sample from its base random seed through every invertible layer and verify the accumulated log determinant. This concrete audit is more useful than treating a flow as a black box.

Study the cited primary sources, then reproduce a small benchmark with a known posterior before moving to an expensive simulator. Compare a neural posterior against an analytic or high-accuracy reference, evaluate SBC rank uniformity, measure credible interval coverage and width, and test posterior samples on predictive checks. Preserve the prior, simulator version, seed, parameter transform, and evaluation design.

Read the project’s crop-model assumptions and unresolved decisions before designing an inference task.

An inference experiment should have a frozen simulation manifest. Record parameter support and transforms, prior sampling algorithm, simulator version and input files, observation operator, random generator and seed policy, summary calculation, density estimator, optimization schedule, and stopping rule. Hash the simulator inputs and source commit. If one component changes, create a new experiment ID and retain prior checkpoints. This makes a posterior sample auditable rather than an opaque array detached from the assumptions that generated it.

Before interpreting a posterior, inspect prior predictive draws in the original units. Plot ranges and quantiles for each parameter and each observation summary. Mark simulator failures and physically implausible outputs instead of deleting them without explanation. If failure probability rises in one region, the effective training distribution may differ from the declared prior. The experiment report should distinguish the requested prior from the valid simulation subset and explain how invalid cases are handled.

For posterior summaries, report medians or means only alongside dispersion and dependence. Marginal intervals do not show parameter correlations, multimodality, or a ridge. Pair plots or rank correlations can reveal that two parameters trade off. If the posterior is multimodal, a single point estimate may correspond to a low-density region between modes. Decision quantities can sometimes be more stable than parameters, but their uncertainty still needs calibration under the intended data-generating process.

A compute comparison must use the complete workflow scope. Report simulator calls, failed calls, wall time, preprocessing, training, validation, posterior draws, and per-observation inference latency. Amortized inference may be fast after a substantial upfront cost; per-case inference may be slower but avoid a broad training design. The relevant trade-off depends on the number of future cases and on the cost of maintaining a validated model. Do not use a prediction-only timing as if it were end-to-end research cost.

The full sequence from a toy analytic posterior to a field application should include a decision review. Ask whether posterior uncertainty changes a crop, water, or investment decision and whether the expected loss from an erroneous choice is acceptable. If not, the next step may be better observation design or a simpler robust policy rather than a more expressive posterior network. Chapter 22 develops the value of selecting observations, while Chapter 23 reviews current evidence and risks. If an observation operator or field data are not available, write the limitation explicitly and keep the experiment simulator-only. Chapter 19 adds structured observation sets but does not remove the need for these inference diagnostics.

When comparing diagnostics, write down the random experiment each one represents. SBC repeatedly samples a parameter from the prior, simulates data, draws a posterior sample, and ranks the true parameter among posterior draws. Its rank distribution tests the joint simulator-and-inference procedure under that prior. Coverage estimates how often a stated credible region contains the truth under a specified evaluation distribution. A distance-based rank method such as TARP examines relative distances between the truth, posterior draws, and reference points. CRPS scores a predictive distribution against outcomes and rewards both calibration and concentration. These quantities are not interchangeable, and no single pass can certify the whole inference pipeline.

Monte Carlo uncertainty belongs beside every empirical diagnostic. If a nominal 90% interval is tested over a small number of independent cases, its observed coverage can move substantially by chance. Report the number of independent simulation cases, the interval construction, any binomial uncertainty, and the width or sharpness of the intervals. Repeated samples from one season are not independent seasons. If the intended target is future seasons, hold out whole seasons and compute uncertainty at that blocking level rather than treating daily rows as independent replicates.

Diagnostics can disagree without one implementation being wrong. A posterior can have acceptable marginal coverage while missing dependence between parameters; an average proper score can hide errors in a rare drought regime; and a rank histogram can appear uniform while the model fails for a specific modality-missingness pattern. Slice results by the factors that define deployment, such as evidence count, observation type, season, and parameter support, while controlling the number of comparisons. The analysis plan should state which failures block promotion and which are monitored warnings before results are inspected.

Finally, a credible interval has meaning only relative to the posterior model and data-generating assumptions used to compute it. A 90% interval is not a guarantee that nine out of ten future farm outcomes will fall within its range. That empirical interpretation requires an evaluation cohort that reflects the future use case, an observation process that is represented correctly, and a validation split that preserves relevant dependence. Where those conditions are unavailable, report a simulation-based diagnostic as such and leave the field-validity question open.

