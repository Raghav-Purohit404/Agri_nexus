# 07 — Calibration: learn only what evidence can identify

## What you will learn

Calibration chooses parameter values or distributions that make a model consistent with observations under a specified likelihood. This chapter explains why calibration is not the same as copying observed yield into a prediction, why a good fit can still be non-identifiable, and how the project resolves evidence through Generic → Regional → Farm → Plot levels. You will derive a precision-weighted shrinkage update, interpret posterior contraction, and trace candidates through a promotion gate that compares them with simpler baselines on held-out seasons. The chapter also covers leakage, parameter transforms, observation error, independent seasons, rollback, and the difference between simulator hindcast and field calibration. One toy coding lab implements a normal-normal multiplier update using invented values only. By the end, you should be able to identify when a calibration result is prior-dominated and when a candidate has enough independent evidence to be considered for promotion.

The practical goal is controlled adaptation: the twin can learn from new evidence without erasing earlier knowledge or promoting a fragile estimate. Every step is inspectable, versioned, and reversible. If a result changes, you should be able to tell whether the cause was new observations, a different prior, an altered likelihood, or changed simulator code.

## Prerequisites

Read Chapters 3 through 6. You should understand parameters, likelihoods, posterior distributions, uncertainty intervals, and season-blocked evaluation. The hierarchy means calibration may report a generic or regional estimate even when a plot-specific fit is unsupported. It is valid for the most specific parameter value to remain inherited from its parent level; a missing local estimate is not a software failure. Keep the distinction between a calibration candidate and an active parameter set explicit. The book's toy lab is not a crop calibration system and its numbers are not evidence about the pilot.

A calibration report should make the target variables, plot scope, season range, source status, and model version visible. It should state whether uncertainty is conditional on a fixed structure or includes discrepancy. These details let another agronomist or analyst decide whether the result is relevant to a different property or management question. A fitted value is never a context-free crop constant. It is conditional on crop variety, soil support, management, climate, observation method, and the calibration population. Preserve that context when exporting a parameter set or discussing it in a report.

## Labs in this chapter

**Lab 7.1 — Precision-weighted multiplier shrinkage.** Given synthetic simulated and observed values, form ratios and combine their Normal likelihood with a Normal prior. Return the posterior mean and variance, including the no-data prior-only case. Tests check the arithmetic, variance contraction, and invalid data. The reference solution is private and uses no project database. The exercise demonstrates partial pooling for a scalar toy parameter; it does not replace the hierarchical model, season-blocked testing, or the promotion gate.

The lab's shared multiplier is intentionally much simpler than the application hierarchy. It assumes all synthetic ratios measure one common factor with equal known error. The exercise is useful because the posterior can be calculated exactly and reviewed by hand, so it exposes the role of prior strength and observation precision without confounding the lesson with a crop simulator. The single-lab test suite intentionally includes a wrong implementation that confuses observed yield with a ratio. Read the assertion output and explain why a unit-looking numeric value can be wrong even when it lies near the prior mean.

## Chapter in brief

Calibration changes model parameters using evidence, but sparse evidence often cannot identify a plot-specific value. The project resolves parameters through generic, regional, farm, and plot levels and uses shrinkage so weak local data do not override a more stable parent estimate. Candidate fits must preserve data provenance, use only information available before the prediction date, and be evaluated with season-blocked held-out outcomes. A promotion gate compares probabilistic scores and physical checks against the currently active parent and simpler baselines. D1 requires residual learning to beat the best simpler comparator after several hundred pooled plot-seasons; the exact count is supplied by the evaluator rather than invented as a default. The current emulator remains NOT PROMOTED because coverage, physical-sanity, and range checks failed. A promising fit is a candidate, not a validated active model.

A safe system never overwrites its active parameter set as soon as fitting finishes. It stores the candidate, its fit inputs, diagnostics, and out-of-sample results; then an explicit gate decides whether it can become active. This separation preserves a rollback path and ensures that an agent or user cannot silently turn a proposal into a production model.

## What calibration can and cannot do

A model parameter is not necessarily directly observable. Crop water productivity, root depth, canopy growth, and stress thresholds influence outputs in overlapping ways. Calibration asks which parameter settings are compatible with the observed variables and their uncertainty. It does not guarantee that the fitted values correspond to unique physical truths. If two parameters compensate for one another, many combinations may fit the same yield series. More flexible models can fit more closely while becoming less identifiable.

The observation model matters. A measured yield has sampling and handling error, potentially mixed harvest areas, and unit conversions. A canopy observation may come from a satellite pixel larger than the plot and be affected by clouds or background vegetation. Soil moisture readings have sensor depth and calibration error. A likelihood should express the observation process and quality limitations rather than treating every value as exact. Provenance and data-quality flags help determine which observations may enter a fit.

Calibration also needs the correct prediction target. If the goal is a forecast issued before planting, features cannot include in-season rainfall, harvest, or a later satellite image. If the goal is a mid-season update, only observations available by that date may be used. A data pipeline that randomly splits daily rows may place the same season in both training and testing, leaking weather and management structure. Evaluation should hold out entire seasons and, when the deployment question demands it, farms or zones.

## Hierarchical partial pooling

The project hierarchy is Generic → Regional → Farm → Plot (and may later include Zone). Generic parameters come from a documented library or source. Regional values represent supported local evidence. Farm and plot levels are refined only when observations justify them. A lower level does not automatically replace a parent; only candidates that pass the promotion gate become effective at that scope.

For one scalar parameter, suppose plot observations $z_i$ are modeled around a plot mean $\theta$ with known standard deviation $\sigma$, and the plot mean has a Normal prior centered at parent value $\mu_p$ with spread $\tau$. The posterior weight on the sample mean is

$$
w = \frac{n/\sigma^2}{n/\sigma^2 + 1/\tau^2}, \qquad \hat\theta = w\bar z + (1-w)\mu_p.
$$

As observations increase or measurement noise decreases, $w$ rises and local evidence matters more. As parent uncertainty tightens (smaller $\tau$), a small local sample shrinks more strongly toward the parent. With no observations, the estimate remains the parent. This is a simplified conjugate illustration; real crop calibration may use nonlinear simulators, transformed parameters, multiple observation types, and estimated hyperparameters.

```python path=farm_twin/calibration/hierarchy.py lines=35-43
# exact shrinkage implementation extracted at PDF build
```

The implementation handles no-data and zero-spread boundary cases explicitly. Calibration operates on a suitable parameter scale: positive rates may be modeled on a log scale, while fractions may use a logit transform. Transforming only the fit but forgetting to transform uncertainty or bounds can create invalid parameter draws. The transform and back-transform belong in the parameter contract.

Partial pooling balances local adaptation against overfit. At plot level, the model specification requires at least five observations per fitted parameter; with less support, do not fit that level. Identifiability checks also inspect posterior contraction. A parameter contracting by less than 20% from prior uncertainty is reported as not identified and left at the parent level. These are project rules, not universal statistical thresholds, and their interpretation depends on the observation design and prior quality.

## Identifiability and experimental design

Structural identifiability asks whether distinct parameter values can be distinguished given the model and observation design, even with perfect data. Practical identifiability asks whether the available noisy observations constrain the parameters enough. Before fitting, sensitivity analysis can identify parameters to which the selected outputs respond. Profile likelihood or posterior diagnostics can reveal ridges and multimodality. A posterior that resembles its prior may simply be weakly informed; a narrow posterior can still be wrong if the likelihood or model structure is misspecified.

The information content of observations depends on when and where they are collected. Repeated measurements of the same variable under nearly identical conditions may add less information than a contrasting irrigation treatment or a soil-moisture profile at different depths. A well-designed pilot records interventions as well as outcomes so that the response can be attributed to known actions. If a farmer's actual irrigation differs from a planned schedule, a hindcast must use the executed record. Otherwise, calibration tries to explain an outcome with an action that never occurred.

A Value of Information analysis can help decide whether to collect soil hydraulic measurements, canopy observations, or another harvest outcome. Calibration should not simply add parameters because a model fit is poor. A new parameter can make the posterior less identifiable and increase uncertainty. The chosen parameter set must remain small enough for the available evidence and test design.

## Candidate evaluation and promotion

Calibration creates a candidate parameter set. Evaluation uses blocked cross-validation—such as leave-one-season-out—so each held-out prediction uses only other seasons' information. Candidate and active parent must be compared on the same held-out cases. The gate examines probabilistic CRPS, RMSE by variable, interval coverage, physical sanity, minimum evidence, and parameter stability. A candidate that improves average yield error but breaks water balance or badly worsens canopy error should not be promoted.

D1 sets a stricter residual-model rule: it must use several hundred pooled plot-seasons and outperform the calibrated multiplier baseline on season-blocked holdout. The words “several hundred” do not specify one exact integer; the evaluator must provide `min_plot_seasons` explicitly. The comparison ladder is generic → multiplier → calibrated → hybrid, and the skill score is $SS=1-RMSE_{model}/RMSE_{base}$. The baseline is the best simpler model available, so a complex candidate cannot claim success against an intentionally weak comparator. Positive skill is required but not sufficient. Coverage, range, physical-sanity, and other gates must also pass.

Promotion is a state transition with audit history. A rejected candidate remains rejected with reasons. A promoted candidate becomes active only after the gate; the previous active version is retained for rollback. Drift monitoring can detect a sequence of biased residuals or collapsed coverage and restore a prior version. Human or agent intent cannot bypass the numerical gate; an approval workflow does not convert a failed metric into evidence.

## Current measured status

The dated run log reports a simulator hindcast D1 score of 0.45964 with a year-block bootstrap 95% interval of 0.35156–0.57568. Emulator RMSE was 0.56232 t/ha against 1.04065 t/ha for the fold-selected generic/multiplier comparator, and CRPS was 0.32844 against 0.84252. However, 90% interval coverage was 0.73421, below the required range; physical-sanity and parameter-range checks also failed. The emulator is NOT PROMOTED. The data are simulated with realized-season weather, not field outcomes, so this experiment assesses simulator emulation, not farm yield skill. No exact several-hundred threshold was fabricated; the D1 evaluator must specify it. These figures come from `docs/UPDATE_LOG.md` and `docs/benchmarks/d1_year_blocked_aquacrop_fasttwin_20_181.json` and remain tied to that dated execution.

This is a useful calibration lesson: a candidate can have substantially lower error and still fail promotion. Calibration or emulation optimizes selected metrics under its data assumptions; promotion checks the broader model contract. A test report should preserve every gate outcome, not just the favorable score.

## Alternatives and trade-offs

| Calibration approach | Strength | Limitation | Use when |
|---|---|---|---|
| Fixed literature parameters | Transparent and easy to reproduce | May not transfer to local crop/soil conditions | Source is suitable and uncertainty is retained |
| Global multiplier | Low dimensional and data efficient | Corrects aggregate bias, not process causes | A simple baseline with enough paired seasons |
| Hierarchical partial pooling | Shares information while allowing local updates | Requires defensible hierarchy and hyperpriors | Related farms/plots with uneven evidence |
| Full mechanistic parameter fit | Can represent richer process response | Expensive and often weakly identified | Diverse observations and strong diagnostics exist |
| Residual ML | May capture remaining systematic patterns | Needs large independent dataset and leakage-safe evaluation | Only after D1 sample and promotion gates pass |

Complexity should rise only when held-out evidence justifies it. If the multiplier is as accurate as a complex fit, the simpler model is preferable and easier to inspect.

A more complex method is not justified by its name or flexibility. It must improve a decision-relevant held-out score without breaking physical constraints and with uncertainty that is adequately calibrated. When it fails, the parent remains active and the reason is recorded. This makes a rejected candidate a useful research result rather than a hidden implementation error.

## Limitations and risks

Calibration can reproduce the wrong model under a biased observation system. It can also overfit one season, leak future data, fit correlated parameters that are not separately identifiable, or treat imported model-derived targets as measurements. Hyperpriors may dominate sparse plot data. A structurally missing process can appear as a parameter shift. For these reasons, scientific review includes priors, likelihood, residual plots, posterior contraction, physical checks, split design, and independent evidence—not only optimizer convergence.

The current promotion gate is a software contract, and its available tests use synthetic cases. The D1 benchmark is an experiment with simulator output. Neither provides measured validation on the Jodhpur pilot. Several crop and soil parameter sets are unverified, and the field outcome count is inadequate for broad generalization claims. A calibration candidate must carry a visible warning until approved by the gate and supported by data appropriate to its intended scope.

A successful promotion is still scoped to the evidence population and prediction task used by the gate. It does not authorize transfer to a different crop, state, soil type, or horizon without supporting evidence. After deployment, monitoring is needed because providers, management, and climate conditions can drift. Rollback only works if prior versions and their metadata were retained.

## Build-yourself lab

Complete Lab 7.1. For the synthetic ratios from the README, compute prior precision, observation precision, posterior variance, and posterior mean by hand before running the tests. Confirm that the no-observation case returns the prior, and inspect why the wrong mutant fails: it mistakenly uses absolute observed yield instead of observed/simulated ratios and weights the prior incorrectly. Then write a one-paragraph critique naming at least four assumptions of the Normal-normal update. Do not apply this exercise to real crop data; the model assumes independent ratios with known common error and a shared scalar multiplier.

Run `python tools/book_labs_check.py lab7_1_multiplier_shrinkage`. The checker proves the starter fails, private reference passes, and a deliberate mutant is rejected. Record the exact outcomes. A passing toy lab supports only the stated conjugate calculation, not the production calibration backend or any parameter promotion decision.

Write down your hand calculation with units and then compare it to the test result. The parameter is dimensionless because it is a ratio of two yields with identical units; if the input units differ, the ratio is invalid. This simple check shows why dimensional analysis belongs in calibration too. Retain the synthetic label even if you reuse the code in another educational example.

## Common mistakes

- Fitting plot-specific parameters when the evidence is too sparse.
- Interpreting an optimizer's best fit as a uniquely identified physical truth.
- Using the same season in calibration and evaluation through random row splits.
- Calibrating on planned interventions rather than recorded executed actions.
- Comparing a candidate with a weak baseline instead of the best simpler model.
- Promoting based only on a lower RMSE while ignoring coverage and physical constraints.
- Treating a simulator-to-simulator hindcast as field validation.
- Inventing an exact sample threshold where the project specifies “several hundred.”
- Dropping the previous active parameter set and losing rollback ability.

An additional mistake is to use in-sample fit to choose the parameter count and then report the same cases as independent evaluation. Another is to treat the posterior mean as a certainty and discard posterior draws that are needed for downstream simulation. Preserve the full accepted uncertainty representation, not only a convenient scalar summary. Also avoid changing the comparator or fold design after seeing the candidate score; that turns the holdout into tuning data. Freeze the evaluation protocol before fitting and store it with the candidate artifact.

## Key takeaways

- Calibration combines model, prior, likelihood, and evidence; its output is conditional on all four.
- Hierarchical shrinkage prevents sparse plot data from overwhelming parent knowledge.
- Parameters that remain weakly identified should remain at the parent level.
- Evaluation must hold out seasons and use only information available at the prediction time.
- The candidate promotion gate checks probabilistic skill, coverage, variable errors, physical sanity, evidence, and stability.
- D1 residual ML needs several hundred pooled plot-seasons and must beat the best simpler comparator.
- Current emulator results are NOT PROMOTED because coverage, physical-sanity, and range gates failed.
- Neither a calibration algorithm nor a passing synthetic test establishes field validity.

The result should include a named scope and lifecycle status, such as candidate, rejected, validated, active, or retired, along with the gate evidence. A plot parameter that fails identification should clearly show inheritance from its parent. This is more honest than presenting a highly local number whose data cannot distinguish it from noise.

## Study questions

1. Derive the precision-weighted shrinkage weight and explain its limits.
2. What does it mean for a parameter to be weakly identified?
3. Why are parameter transforms used for positive rates and fractions?
4. How can repeated observations fail to add much calibration information?
5. Why must a held-out season be absent from every calibration and tuning step?
6. What is the D1 comparator ladder and how is skill score calculated?
7. Which promotion conditions did the current emulator fail?
8. Why is a simulator hindcast not a field validation result?
9. What must happen to a previous active parameter set after promotion?
10. Why should the project not invent an exact value for “several hundred”?

Answers are in Appendix E1. Chapter 8 covers sequential state assimilation and how observation updates differ from parameter calibration.

## Source notes

The hierarchy and shrinkage implementation is in `farm_twin/calibration/hierarchy.py`; identifiability and parameter backends are in `farm_twin/calibration/`. Promotion rules and lifecycle behavior are in `farm_twin/calibration/promotion_gate.py`. D1 override details are in `docs/model_decisions.md` and `docs/spec_digest.md`; current measured emulator metrics are in the 2026-12-13 section of `docs/UPDATE_LOG.md` and the named benchmark JSON. Lab 7.1's values are synthetic hand-calculations. The current D1 artifact is a simulator hindcast and is explicitly not field validation.

The exact thresholds and lifecycle claims in this section come from versioned project decisions and code, not generic claims about Bayesian calibration. In particular, the D1 override replaces an earlier low sample threshold. Read the latest model decision and update log before reusing these values in a new experiment or publication. A dated run log may be superseded by later results, but the historical report should remain intact and clearly scoped. Cite the latest committed artifact for current status and retain older evidence when explaining a model decision over time.

## Further reading

Read the hierarchy specification and D1 decision record before interpreting any calibration output. Then inspect `tests/test_promotion_gate.py`, `tests/test_calibration_backends.py`, and the year-blocked benchmark metadata. Compare the candidate and parent predictions fold by fold. If you cannot identify what information was available before each held-out prediction, the evaluation is not leakage-safe. The next chapter shows how a state estimator updates latent state from observations, a different operation from fitting parameters across seasons.

For a practical review, inspect the fit configuration, observation manifest, candidate registry record, held-out predictions, gate metrics, and lifecycle history as one chain. A single summary table is not enough to reproduce the decision if the fold assignments or parent version are missing. Chapter 8 will again emphasize that an observation update should remain traceable and should not rewrite the source record. In the next chapter, compare sequential state assimilation with across-season parameter fitting: both use observations, but the target and update semantics differ. Keeping that boundary explicit prevents a state correction from being misreported as a learned crop parameter.
