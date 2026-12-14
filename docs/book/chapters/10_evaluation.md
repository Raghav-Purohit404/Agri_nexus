# 10 — Evaluation: evidence must match the claim

## What you will learn

The chapter treats evaluation as a design exercise rather than a final score-generating command. By the end, the reader should be able to challenge a result by asking what was predicted, when the prediction was made, what information it used, and which examples were genuinely independent. Those questions are prerequisites for interpreting any reported model metric.


This chapter turns model evaluation into a claim-specific protocol. You will distinguish software correctness, simulator agreement, retrospective prediction, prospective prediction, and field validation. You will learn why season and field blocks must be kept intact, why feature availability is defined at decision time, how to report uncertainty and subgroup failures, and why a comparison must use the same test cases and information. A worked example follows the project’s year-blocked emulator audit and interprets both its positive skill score and its failed promotion gates. Two small labs implement blocked split validation and an explicit skill score so that leakage and undefined baselines become visible. You will finish by writing an evaluation manifest before looking at the held-out outcomes.

## Prerequisites

Before constructing a split, examine the observation table and identify repeated measurements, shared weather, overlapping plots, and duplicated source records. A unique row identifier does not make two rows statistically independent. Keep the original identifiers, even if they are replaced by hashed identifiers in a public report, so split membership can be audited without exposing unnecessary personal data.


Chapters 5–9 introduced provenance, uncertainty, calibration, assimilation, and FastTwin. This chapter assumes a table of examples with a target, prediction, season identifier, optional field identifier, and feature availability metadata. Evaluation begins only after the target is defined. “Yield prediction” must specify crop, harvest period, area basis, moisture basis, and whether the prediction is made before planting, during the season, or after harvest. A target that changes meaning across records cannot be rescued by a more elaborate metric.

A split is an assignment of independent units to fitting, calibration, and test roles. When rows from the same season share weather or management, the season is the unit. When the aim is transfer to a new farm, farms or fields may need to be the unit too. The split design follows the intended deployment claim; it is not chosen after observing which partition gives the most attractive score.

## Labs in this chapter

The first contract returns integer positions that can be applied consistently to each aligned array. It does not sort or mutate the input. The second contract compares the candidate with one fixed baseline on the exact same actual values; the score has no meaning if each model is scored on a different subset.


**Lab 10.1 — Season-blocked split.** Assign whole seasons to train or test using an explicit seeded generator. The result must be deterministic, contain both partitions, and never divide a season.

**Lab 10.2 — Baseline skill score.** Compute $1 - RMSE_{model}/RMSE_{baseline}$ on paired, finite observations. Reject unequal lengths, non-finite inputs, and a zero baseline RMSE rather than silently returning an undefined value.

The checker demonstrates starter failure, private reference success, and deliberate-mutant failure. The split lab uses only synthetic season labels, and the metric lab uses hand-calculated numbers. Neither fixture is an agricultural observation or evidence about a production model.

## Chapter in brief

The practical workflow begins by specifying the decision, issue date, target, and acceptable evidence. It next freezes feature definitions and an independent-unit split. Only then should model selection and test scoring proceed. This ordering helps prevent silent changes to the question after results become visible. A reproducible manifest records both the design and the resulting predictions.


An evaluation score supports only the claim represented by its target, data source, split, feature timing, comparator, and uncertainty calculation. Random row splits can leak shared season information. Season-blocked evaluation estimates transfer across seasons, while field-blocked evaluation addresses spatial transfer. A positive skill score is a relative error result, not proof of physical realism, calibrated uncertainty, operational safety, or field validity. The FastTwin audit’s positive skill coexists with insufficient interval coverage, physical-sanity failures, and out-of-range cases; therefore the model remains NOT PROMOTED. Evaluation design and gates must be declared before the held-out data are opened.

## Claims form an evidence ladder

A unit test establishes that a function follows a defined contract for tested cases. Integration tests establish that modules exchange data as intended. A golden fixture checks a model output against a specified reference setup and tolerance. Simulator-to-simulator comparisons test whether one implementation reproduces another. Historical observational evaluation tests whether predictions align with recorded outcomes under the chosen split. Prospective field evaluation tests predictions recorded before outcomes exist. A randomized intervention study can support causal claims about treatment effects. These are not interchangeable levels.

A model can pass every software test and still be scientifically wrong because its parameters, boundary conditions, or target population are inappropriate. Conversely, an imperfect model may still help rank scenarios, but that decision claim requires evidence suited to ranking and decision cost. Every report should name the claim and its evidence level in plain language. Use terms such as “coded,” “unit tested,” “integrated,” “simulator benchmarked,” “historically evaluated,” and “field validated” precisely.

For the current FastTwin benchmark, the targets are generated by the AquaCrop reference workflow. Agreement with those outputs says how well the emulator approximates that workflow on the specified split. It cannot establish expected yield for a Jodhpur plot. The reference simulator itself has assumptions and may not represent local varieties, soil layers, irrigation practice, or farmer behavior. A second model trained on those simulated labels inherits these limitations.

## The split must reflect deployment

Suppose a dataset contains ten years of daily weather and one annual yield for each of several plots. Randomly splitting plot-year rows can place a year’s shared weather in both fitting and test sets. Randomly splitting daily rows is even more severe: adjacent days from the same crop season are near duplicates. The resulting test score estimates interpolation among familiar conditions, not transfer to a new year.

For a new-season claim, group all observations from a season into one fold. For a new-field claim, group by field or farm. For a claim about a new season on a new farm, use a grouped design that holds out both dimensions or report separate tests. If the dataset is small, blocked cross-validation gives several folds, but each fold must respect the dependence structure. Report the specific seasons and farms in each fold so that another researcher can reproduce the partition.

The calibration partition is distinct from the final test partition. A model or interval method may use calibration outcomes to choose a quantile or threshold, but those outcomes cannot also serve as the independent test. Hyperparameter selection belongs in inner folds of training data. The outer held-out block is opened once for final evaluation. Repeatedly inspecting that block and revising the model turns it into development data, even if the code still calls it “test.”

Temporal ordering can matter beyond grouping. A rolling-origin evaluation trains on earlier seasons and tests on later ones, which more closely resembles deployment under drift. A blocked but nonchronological split estimates transfer to unseen seasons drawn from a similar era. State which estimand is intended; do not treat the protocols as equivalent.

## Feature timing and leakage audit

Every feature should have an “available by” timestamp relative to the prediction issue time. Historical rainfall is available after it is observed; realized seasonal total rainfall is not available at pre-season planting. A post-season emulator can use it, but the resulting score cannot be described as a pre-season forecast. The same applies to harvest area, final irrigation totals, soil tests collected after the decision, and management variables entered retrospectively.

Leakage can be direct, such as including the target in a feature table, or indirect, such as normalizing with statistics calculated over all seasons, selecting variables after inspecting test performance, or fitting a spatial interpolator with held-out field measurements. Preprocessing, feature selection, imputation, and tuning must be fit on the training partition only. If a provider revises historical weather values, preserve the data version used at prediction time and the later revision separately.

A useful audit table lists feature name, unit, provenance, timestamp, missingness rule, training transformation, and whether it is available for the declared decision. Any feature without a credible time and provenance should be excluded or trigger a narrower claim. Missing is not zero, and “not recorded” does not imply “no irrigation.”

## Metrics, uncertainty, and decision context

For paired predictions, RMSE is the square root of mean squared error and penalizes large misses. MAE is less sensitive to extreme errors. Bias is the mean signed error and detects systematic over- or under-prediction. $R^2$ can be negative on a test set and depends on outcome variance; it should not replace an error in physical units. For probabilistic predictions, use proper scores such as CRPS and report interval coverage together with interval width. Coverage without sharpness rewards uselessly broad intervals; narrow intervals without coverage are overconfident.

When seasons are the independent blocks, uncertainty intervals around metrics should resample or otherwise account for seasons, not individual rows. A year-block bootstrap samples year identifiers and retains all rows inside each sampled year. With very few blocks, the resulting interval itself is uncertain; disclose the number of blocks and avoid overstating precision. A narrow row-level bootstrap interval can be misleading when years share common shocks.

Compare models on identical cases. A skill score such as $SS=1-RMSE_{candidate}/RMSE_{baseline}$ is positive when the candidate’s RMSE is lower. The baseline must be declared and fitted without test leakage. For a model ladder, the relevant baseline is the best simpler model selected using training data, not the weakest comparator found after testing. Report raw errors for both models as well as the score; a ratio hides scale.

A model that helps a water allocation decision needs additional analyses: water balance, constraint violations, downside outcomes, and decision regret relative to a feasible alternative. A lower average yield error does not automatically imply better water or financial decisions. Metrics should include failure modes that correspond to the cost of acting on the prediction.

## Worked interpretation: the emulator audit

The project’s forward audit uses 20 simulator parameter scenarios across 23 crop years, yielding 460 simulated plot-season outputs and 19 held-out year blocks. The recorded skill score is 0.45964 with a year-block bootstrap 95% interval of 0.35156–0.57568; RMSE is 0.56232 versus 1.04065 for the fold-selected simpler comparison, and CRPS is 0.32844 versus 0.84252. These are simulator-derived hindcast metrics with realized seasonal weather summaries. They are not field outcomes and do not estimate pre-season forecast skill.

The nominal 90% interval coverage is 0.73421. The audit also failed physical-sanity checks, and some held-out folds fell outside training support. The evidence therefore says: the candidate improved the recorded average error and probabilistic score against its selected comparator in this simulator experiment, while failing other predeclared safety gates. It does not say the candidate is ready for operational use. The correct status remains NOT PROMOTED. Positive skill and promotion are separate conclusions because the latter requires all gates, not one attractive metric.

A transparent report preserves the run artifact, source commit, simulator version, input and prior hashes, seed, feature timing, fold identities, metrics, uncertainty method, and gate outcomes. If a result is rerun, create a new immutable artifact rather than replacing this historical record. That practice lets another analyst distinguish a changed model from changed inputs or software.

## Protocol before the run

A protocol should also state how missing targets and failed simulations are handled. Excluding difficult records after model output is observed can create optimistic selection. Define exclusions using source-quality criteria independently of candidate performance, report the number and reason for each exclusion, and retain a data-flow record from raw input to final scored row.


Write a protocol containing the target definition, intended user and issue time, inclusion rules, independent grouping units, split plan, permitted features, missing-data handling, baseline ladder, metric set, uncertainty calculation, subgroup checks, promotion thresholds, and artifact schema. Freeze its hash before computing the held-out scores. If the protocol must change, record why and label the analysis exploratory.

For each fold, store row identifiers or their stable hashes, train/calibration/test season IDs, fitted preprocessing parameters, model version, random seeds, and prediction outputs. Keep the prediction table separate from observed outcomes until the result is ready to score. This structure is especially important in a continuously calibrated digital twin: future updates must not rewrite the evidence supporting an earlier recommendation.

## Alternatives and trade-offs

The right split depends on the deployment question, and no split estimates every kind of transfer at once. A model intended for existing plots next season needs a temporal test; a product intended for newly onboarded farms needs a spatial test. If those use cases both matter, maintain separate benchmarks and avoid pooling their results into a single average that obscures the distinction.


| Design | Estimates | Main limitation |
|---|---|---|
| Random row split | Interpolation among sampled rows | Leaks shared season/field structure |
| Season-blocked split | Transfer to unseen seasons | Does not test transfer to unseen farms |
| Field-blocked split | Transfer to unseen locations | May mix time periods and weather regimes |
| Rolling-origin test | Future prediction under temporal drift | Fewer usable training years early in sequence |
| Prospective evaluation | Performance at actual issue time | Slow, costly, and requires frozen predictions |

A random split can be suitable for independent laboratory samples, but agricultural panel data rarely meet that assumption automatically. Block structure should be justified from data collection and deployment. Where multiple transfer axes matter, report more than one holdout instead of forcing a single score to answer every question.

## Limitations and unresolved questions

The historical records available for many small farms may be sparse, unevenly measured, and selected by which farmers keep records. Such data can support descriptive summaries but may not support precise generalization. A confidence interval around a metric quantifies sampling variation under its resampling assumptions; it does not correct missing-not-at-random records or a mismatched target population.


The available simulator audit has only 19 held-out year blocks, includes simulator-generated targets, uses realized seasonal weather summaries, and failed coverage and physical-sanity checks. The uncertainty interval for skill reflects the documented year-block bootstrap, but it cannot capture model discrepancy between the simulator and actual farm outcomes. No field validation is claimed here. More independent evidence may change model ranking, but current promotion status must not be inferred from anticipated future data.

No evaluation protocol eliminates every form of bias. The group identifier may not capture all dependence; weather products can be revised; selection into observed farms can be informative; and a small set of unusual seasons may dominate practical risk. Subgroup analysis can itself become unstable when groups are small. Predefine meaningful summaries and show counts and uncertainty rather than repeatedly slicing until a favorable result appears.

## Build-yourself labs

In Lab 10.1, inspect the returned season IDs rather than only row counts. Demonstrate determinism under the same seed and ensure that an invalid fraction is rejected. Consider whether the chosen random group split supports the hypothetical deployment claim. If the objective is future seasons, explain why a chronological split may be preferable even though the toy lab does not implement it.

In Lab 10.2, calculate the score by hand for a candidate RMSE of 2 and baseline RMSE of 4; then reverse the values and confirm the score is negative. Add tests for mismatched lengths, NaNs, empty arrays, and a perfect baseline. Run both lab checkers. The private reference files are intentionally ignored by Git so students must implement the public contract themselves.

These toy tests do not establish that a dataset is independent or that an interval is calibrated. They only enforce small implementation contracts. The scientific work is in defining what constitutes an independent block, freezing the protocol, maintaining provenance, and interpreting evidence at the level actually supported by the design.

## Common mistakes

When a block bootstrap is used, resample the independent block with replacement and retain its associated predictions and observations together. State whether duplicate sampled blocks are kept, how metrics are pooled, and how many bootstrap replicates were used. Reproducible uncertainty requires a fixed generator seed and saved resampled block identifiers or an equivalent deterministic recipe.


- Randomly splitting dependent rows and describing the result as future-season skill.
- Using realized future weather in a pre-season feature set.
- Fitting preprocessing or choosing thresholds with held-out outcomes.
- Reusing a calibration block as an independent test set.
- Reporting $R^2$ without an error in physical units.
- Reporting interval coverage without interval width or block counts.
- Bootstrapping rows when seasons are the independent units.
- Comparing models on different observations or different information.
- Treating a positive skill score as proof of scientific validity.
- Calling simulator-derived targets field validation.

One subtle error is allowing repeated model revisions after seeing the test score while continuing to call the set held out. A test set becomes part of the development feedback loop once its results influence design choices. Preserve an untouched outer set or collect new prospective data for the next confirmatory claim. Record exploratory analyses honestly rather than retroactively presenting them as prespecified.

## Key takeaways

A disciplined evaluation may conclude that the current evidence is inadequate. That is a useful engineering outcome: it identifies whether the next effort should collect field measurements, repair feature timing, broaden simulator scenarios, or improve physical constraints. It is more scientifically valuable than an unsupported success label that cannot guide a safe decision.


- Define the prediction claim, target, issue time, and evidence level before scoring.
- Split by the independent unit relevant to transfer: season, field, or both.
- Fit preprocessing and select models using training data; reserve test outcomes for final evaluation.
- Audit every feature for its true availability at prediction time.
- Report error in physical units, probabilistic scores, interval coverage and width, and block-aware uncertainty.
- Positive relative skill does not imply physical sanity, operational safety, or field validity.
- FastTwin remains NOT PROMOTED because the required gates failed despite positive skill.

These practices make a result reproducible and interpretable rather than merely impressive. A careful negative or mixed finding can still guide the next experiment. In the Farm Twin, the strongest evidence is the evidence whose source, limits, and decision relevance are all visible.

## Study questions

1. What evidence does a golden fixture provide, and what does it not establish?
2. Why should a season be held out as a group for seasonal forecasting?
3. Explain direct and indirect feature leakage with one farm-data example each.
4. How does calibration data differ from a final test block?
5. Derive the skill score for candidate RMSE 2 and baseline RMSE 4.
6. Why can a model with positive skill fail a promotion gate?
7. How does a rolling-origin split differ from a randomly selected season block?
8. What metadata belongs with a benchmark artifact?
9. Why should a bootstrap preserve season clusters?
10. What evidence would support a prospective field-validation claim?

Answers appear in Appendix E1. Chapter 11 turns evaluation outputs into a decision analysis under uncertainty and consequence.

## Source notes

Metric definitions in this chapter are elementary and stated in full rather than delegated to a package default. The precise split and benchmark gate are project-specific decisions. Refer to the versioned audit artifact for details; the explanatory examples in the text are hand-worked or synthetic and should not be interpreted as new observations.


The FastTwin metrics in this chapter are transcribed from `docs/benchmarks/d1_year_blocked_aquacrop_fasttwin_20_181.json` and the preliminary artifact `docs/benchmarks/real_aquacrop_fasttwin_50_181.json`. The project’s evaluation and feature-split utilities are in `farm_twin/ml/`; the published benchmark manifests remain the source of record. This chapter did not rerun the scientific experiments. The specific skill and coverage values are simulator evidence, not field outcomes.

The mathematical definition of RMSE and the relative skill score is stated explicitly so the report can be checked independently. The evaluation design follows the project rule that folds are blocked by season and field or zone, features exist at prediction time, and intervals are calibrated on held-out seasons. Any departure must be documented rather than hidden inside a metric helper.

## Further reading

When reading published agricultural model studies, inspect how validation locations and seasons were selected, whether parameter calibration overlapped validation observations, and what information was available at prediction time. Differences in these choices often explain apparently conflicting performance claims. A fair comparison starts with aligned targets, data access, and evaluation units, not with model names.


Review `docs/model_decisions.md` for the D1 promotion gate, `docs/spec_digest.md` for project evidence constraints, and the audit JSON for exact fold and hash metadata. Read a primary treatment of grouped cross-validation and proper scoring rules before designing a production evaluation. Then write a one-page protocol for a specific farm decision, including the issue time and independent unit; if those cannot be defined, the intended claim is not yet testable.

A useful follow-up is to compare the benchmark’s fold-selected simpler baseline with a calibrated multiplier under the exact same held-out years. Preserve the baseline selection procedure inside the training folds. Do not use test outcomes to select the “best simpler model,” since doing so gives the comparison information unavailable to a new prediction.
