# 09 — FastTwin: a surrogate is not the simulator

## What you will learn

This chapter explains the role of a fast emulator: approximate a reference simulator over a defined input domain so repeated scenario analysis costs less. You will trace Latin hypercube sampling, training of a small gradient-boosted tree model, season-blocked calibration of split-conformal intervals, an input-range guard, and fallback to the full simulator outside the supported domain. We will compare speed with predictive evidence, examine why random splits leak seasonal structure, and separate emulator accuracy against a simulator from field prediction skill. Two labs implement an inclusive range guard and a finite-sample conformal residual quantile using synthetic arrays. The current benchmark results are measured but not promoted: one preliminary run lacks the D1 comparator and scale, while the larger year-blocked run failed coverage, physical-sanity, and range gates. The main lesson is that fast inference is useful only inside a validated envelope with a safe fallback.

You will also learn to ask what question the emulator is allowed to answer. A post-season hindcast using realized weather may help compare simulator outputs, while a pre-season decision needs forecast or climatological inputs available at decision time. The same fitted object can have very different validity depending on feature timing and scenario support.

## Prerequisites

Before comparing any numbers, confirm units and aggregation level. A plot-season yield and a daily biomass increment are not interchangeable targets. Preserve the simulator version and crop configuration with the feature matrix; otherwise, the same feature vector may refer to different model behavior. The exercises intentionally avoid these complications so their mathematical contracts remain small and reviewable.


Read Chapters 3, 6, and 7. You should understand features and targets, train/calibration/test partitions, ensemble intervals, and the candidate promotion gate. A simulator emulator learns the output of a simulator; its training targets are not automatically field measurements. Keep this distinction explicit when a benchmark has excellent fit. The toy labs are independent numerical exercises. They do not modify the production emulator or use real agricultural data.

A feature is an input column, and a target is the output the emulator attempts to predict. A season block groups observations from one crop year so they remain together in the split. If the model sees nearly identical seasonal summaries in both fitting and test data, its score may describe interpolation within familiar years rather than transfer to a new season.

## Labs in this chapter

For reproducibility, the checker copies each lab into a temporary directory and substitutes the implementation under test. It expects the starter to fail, the private implementation to pass, and a deliberately incorrect implementation to fail. This three-way result guards against an empty test suite or a test that accepts the wrong behavior. The private implementation is not part of the learner-facing starter.


**Lab 9.1 — Strict input-range guard.** Given feature bounds from training data, return true only when a finite input vector lies within all inclusive bounds. Invalid shapes and non-finite values fail closed.

**Lab 9.2 — Finite-sample conformal quantile.** Given absolute residuals from a calibration partition, compute the order statistic at rank $\lceil(N+1)(1-\alpha)\rceil$, returning infinity if that rank exceeds the sample count. This is the split-conformal finite-sample convention; it is not a guarantee under season dependence. Both labs prove starter/reference/mutant behavior and use synthetic values only.

Read both lab contracts before implementing. The range check must fail closed on malformed or non-finite inputs; it should never widen bounds to accommodate an inconvenient query. The conformal helper defines a one-based order statistic, so edge cases for small calibration sets are part of the statistical meaning, not incidental implementation details.

## Chapter in brief

FastTwin approximates a slower simulator using a supervised model trained on designed simulator runs. A separate season block calibrates absolute residuals for an interval; a later held-out season evaluates the model. The implementation includes Latin hypercube sampling, a pure-NumPy boosted stump regressor, a range check, and a fallback interface. Its interval and range guard support do not establish calibration or safe extrapolation automatically. The reported 50-scenario benchmark showed low RMSE, 0.92 empirical coverage, and a large prediction-only speed ratio but was explicitly NOT PROMOTED because it lacked the D1 calibrated-multiplier comparison and required pooled scale. A separate 460 plot-season forward audit found positive skill but failed coverage, physical-sanity, and range checks. Both use AquaCrop simulator output, not field outcomes.

An emulator can make repeated evaluation practical but introduces an additional approximation layer. Its prediction depends on the reference simulator, design distribution, feature engineering, train/calibration split, fitted weights, and query location. Reproducibility requires recording the whole chain instead of only the emulator class name.

## Why emulate a simulator?

A mechanistic simulator can be expensive when called repeatedly over many scenarios, parameter draws, or optimization candidates. An emulator learns a map from selected inputs $x$ to one or more simulator outputs $y$. After training, it can answer queries much faster inside a region represented by the training data. This can make sensitivity analysis and candidate screening more practical. The emulator is not a replacement for the simulator in every context: it inherits the simulator's structural assumptions and parameter errors, and adds its own approximation error.

A sound workflow separates four tasks. First, design a simulation experiment that covers a justified input domain. Second, fit the surrogate on training scenarios. Third, calibrate uncertainty or residual intervals using data not used for fitting. Fourth, evaluate on independent held-out seasons or scenarios and compare against the simulator and simpler baselines. If those sets overlap, performance is optimistic. If the input distribution is too narrow, the model may appear excellent only because it has not seen difficult cases.

The Latin hypercube sampler stratifies each feature's range so each marginal interval receives one sample per stratum. It improves coverage of marginal ranges over naive random draws, but it does not guarantee realistic correlations or include extreme inputs beyond the specified bounds. Those bounds need provenance. A mathematically uniform range is not automatically a scientifically credible prior.

## Model and interval construction

The current implementation uses a small pure-NumPy gradient-boosted decision-stump regressor. It starts from the mean target, repeatedly fits a one-split tree to residuals, and adds a learning-rate-scaled correction. This makes the example dependency-light and inspectable but less expressive than full LightGBM or other mature gradient-boosting libraries. The number of estimators and learning rate are configurable. Feature scale, categorical encoding, missing values, and target transformations still require explicit handling in a real training pipeline.

For season-blocked conformal calibration, the code masks designated calibration seasons, trains on the remaining seasons, predicts calibration targets, and computes an absolute-residual quantile. It stores feature minima and maxima from training data for a range guard. Prediction returns a point estimate and symmetric bounds around it. This residual method assumes a form of exchangeability between calibration and future cases for its coverage argument. Crop seasons are temporally dependent and may experience drift; a random row split does not satisfy the intended evaluation design. A season-held-out block is more appropriate, and coverage must be measured on the held-out season blocks.

The precise quantile convention matters. The implementation's `np.quantile` uses a quantile level adjusted by `(1-alpha)*(1+1/n)` and NumPy's default interpolation behavior. The lab uses a discrete order statistic with a one-based finite-sample rank. Both are explicit conventions but can differ for small samples. A report must identify which one produced its interval rather than describe them as identical.

```python path=farm_twin/emulator/fast_twin.py lines=98-120
# extracted training, conformal calibration, and feature-bound logic
```

The listing shows that the feature bounds come only from `X_tr`, which is the correct direction for avoiding calibration/test leakage. It then uses calibration residuals to form `q_hat`. The `version_hash` in this class is a compact hash of bounds, alpha, quantile, and training shape; it is not a complete content hash of every fitted stump or source file. Experiment artifacts must therefore retain separate code, data, simulator, and prior hashes, as the benchmark JSON does.

## Range guard and fallback

A surrogate should not silently extrapolate beyond the training support. The emulator's `in_range` checks whether each feature lies within the training minimum and maximum. When a query is outside those bounds, `predict_with_fallback` calls the full simulator and marks that fallback occurred. The caller should preserve this flag and the interval status. A fallback is a safe engineering boundary, not evidence that the emulator handles the out-of-range case.

A rectangular min/max guard is conservative in some directions and permissive in others. It can accept an input combination that lies inside every marginal range but outside the joint training distribution. For correlated variables, a convex-hull or density-based guard may be more informative, but that guard also needs validation and can reject valid rare events. Record which rule is used and keep the full simulator available when accuracy matters.

The range guard should also distinguish feature validity from scientific validity. An input can lie inside training bounds while representing a crop/soil combination never present in training, a physically impossible set of parameter values, or a different simulator version. Version and applicability checks belong in the model registry and service contract alongside the numeric range test.

## Evaluation and comparison

Report more than speed. Useful measures include RMSE and bias for point predictions, CRPS or another proper probabilistic score for distributions, interval coverage and width, physical sanity, and in-range rates. Compare on the same held-out scenarios and with the same simulator and split. Speed should separate training time, calibration time, simulator batch time, and prediction-only time. A large ratio obtained by excluding emulator training is a valid prediction-only measurement, not an end-to-end lifecycle speedup.

The preliminary benchmark artifact reports 300 plot-season simulator outputs across 50 scenarios, with 200 fit, 50 calibration, and 50 held-out observations. On the held-out set, all cases were in range, empirical coverage was 0.92, and RMSE was 0.2329596 t/ha. Simulator total wall time was 221.1421 seconds, while emulator prediction for the held-out batch took 0.0002493 seconds, a reported prediction-only ratio of 147,842. The emulator was NOT PROMOTED because the experiment did not compare against the calibrated multiplier required by D1 and did not meet the required broader evidence. These values are from the dated artifact; no fresh run was performed for this chapter. No field validation is claimed.

A later forward year-blocked benchmark used bundled Tunis climate and AquaCrop-OSPy 3.1.2, with 20 parameter scenarios over 23 crop years, totalling 460 simulator plot-seasons and 19 held-out year blocks. The emulator achieved positive skill score 0.45964 with a year-block bootstrap 95% interval 0.35156–0.57568. It also had lower RMSE and CRPS than the fold-selected generic/multiplier comparison. Nevertheless, 90% interval coverage was 0.73421, physical-sanity checks failed, and some held-out folds were outside training ranges. It was NOT PROMOTED. Realized seasonal weather summaries were used, so this is a simulator hindcast rather than a pre-season forecast or a field evaluation.

This is an important decision example: a surrogate can be very fast and improve average error yet still be unsafe to promote. D1 requires the residual model to beat the best simpler baseline on season-blocked held-out data after several hundred pooled plot-seasons, and the complete gate has additional coverage, physical, and range checks. The exact sample count remains evaluator-configured because the project decision says “several hundred” without an exact integer.

## Alternatives and trade-offs

| Approach | Strength | Weakness | Best role |
|---|---|---|---|
| Full reference simulator | Mechanistic baseline and trusted fixture target | Slower per scenario | Authoritative run and fallback |
| Linear or multiplier surrogate | Simple, interpretable, low data need | Limited nonlinear patterns | First baseline and calibration comparator |
| Boosted trees | Captures nonlinear feature effects with modest compute | Can extrapolate poorly and be hard to interpret | Screening inside a verified range |
| Neural emulator | Flexible representation | More data, compute, and tuning; uncertainty needs care | Large, diverse simulator design |
| Physics-informed surrogate | Can encode known constraints | More design and verification work | When physical invariants can be enforced and tested |

Complexity should be introduced only when a season-blocked evaluation shows a meaningful gain over simpler alternatives. Keep the reference simulator accessible so emulator predictions can be audited and out-of-range inputs can fall back safely.

The simple alternatives also provide useful diagnostics: if an emulator cannot beat a linear or multiplier baseline, its extra capacity may be fitting noise or exploiting leakage. If a tree model misses a known conservation relation, a constrained or physics-informed design may be considered, but it must be tested against the same held-out protocol. Compute savings are one objective among several.

## Limitations and unresolved questions

The present emulator predicts the simulator's output, not observed farm yield. Its training feature set and target must match a real decision time. A feature such as realized seasonal rainfall is only available after the season, so the benchmark is a hindcast/post-season use case, not a pre-season forecast. The boosted stump model's approximation error, conformal interval's coverage assumptions, rectangular range guard, and incomplete compact model hash are all limitations to preserve in documentation.

D1 remains NOT PROMOTED. The 460 plot-season audit is still simulator-derived, and its coverage and physical-sanity failures have not been repaired. The benchmark does not establish that a trained emulator is fit for use on Jodhpur plots or any other field. Do not label a predicted interval as validated or use the emulator as an optimizer's final evaluator unless the promotion policy permits it and a full simulator check is available.

An interval can be narrow because calibration residuals were small in a limited domain, not because uncertainty is truly low. A held-out fold outside the training range reveals a transport failure that average RMSE can hide. Preserve per-fold coverage, interval width, out-of-range counts, and physical warnings instead of reporting only pooled summaries.

## Build-yourself labs

For Lab 9.1, derive bounds solely from a synthetic training matrix and verify that a vector exactly at each endpoint passes. Show that one feature outside the interval, a NaN, or a shape mismatch returns false. For Lab 9.2, calculate the one-based finite-sample rank by hand for nine residuals at alpha 0.2, then test the infinite-bound case when rank is N+1. Explain why a held-out season cannot be used to choose the quantile and also be reported as independent evaluation.

Run `python tools/book_labs_check.py lab9_1_range_guard` and `python tools/book_labs_check.py lab9_2_conformal_quantile`. Each checker expects the public starter to fail, the ignored private reference to pass, and a deliberately wrong mutant to fail. These labs test only defined helper behavior. They do not repeat or validate the benchmark results cited in this chapter.

For the conformal exercise, the one-based order statistic is intentionally different from common software percentile defaults. Do not tune a quantile using the evaluation labels. If the rank is larger than the calibration sample, infinity is the honest finite-sample bound under this convention; a finite replacement would change the stated coverage rule.

## Common mistakes

Also distinguish an interval’s nominal level from its observed coverage. A nominal 90% interval can miss far more often under distribution shift, and a single pooled number can hide poor performance for particular years or ranges. Always retain the calibration sample size, held-out block identities, interval widths, and subgroup diagnostics alongside the headline score.


- Treating emulator speed as evidence of predictive accuracy.
- Calling simulator-to-simulator emulation field validation.
- Calibrating conformal intervals on training rows or evaluating on calibration rows.
- Randomly splitting rows from the same season across fit and test.
- Letting an emulator extrapolate outside training support without fallback.
- Assuming a rectangular range check detects out-of-distribution feature combinations.
- Omitting emulator training/calibration time when claiming total speedup.
- Treating the compact `version_hash` as a complete artifact hash.
- Promoting a candidate on RMSE alone despite poor coverage or physical checks.
- Using realized post-season features in a claimed pre-season forecast.

Another mistake is to report a speed ratio without naming hardware, batch size, warm-up, caching, and which costs were excluded. Prediction-only timing can be useful for service latency, but model fitting, calibration, data generation, and fallback simulation may dominate a full workflow. Keep timing scopes explicit so an optimization decision uses comparable measurements.

## Key takeaways

These safeguards are operational requirements, not optional reporting style. The model registry should refuse unsupported versions or route them to the reference engine, and experiment outputs should include enough metadata to reproduce the split and query. A speed-focused service can still make conservative choices by preferring a slower reference calculation when evidence is incomplete.


- FastTwin approximates a specified simulator over a bounded feature domain.
- Latin hypercube coverage and training bounds do not supply scientifically justified parameter ranges.
- Season-blocked fitting, calibration, and testing are essential for temporal generalization.
- Conformal interval conventions and exchangeability assumptions must be stated.
- The input-range guard and full-simulator fallback make extrapolation risk visible.
- Speed, point accuracy, probabilistic calibration, physical sanity, and field validity are separate evidence claims.
- Both current emulator benchmarks remain NOT PROMOTED for documented reasons.
- An emulator that predicts simulator outputs has not thereby predicted a real farm accurately.

A good emulator report states the supported crop, soil, simulator version, feature timing, training domain, calibration method, held-out split, in-range coverage, fallback behavior, and promotion result. When any of these changes, revisit the interval and accuracy evidence. The exact model should remain a candidate until the predeclared gate accepts it.

## Study questions

1. What is the difference between an emulator and the simulator it approximates?
2. Why should training, calibration, and held-out data be separated by season?
3. What does split conformal calibration require, and why can season dependence violate its assumptions?
4. What does the `in_range` guard measure, and what does it miss?
5. Why is prediction-only speedup not an end-to-end speedup?
6. Summarize the two benchmark results and explain why both remain unpromoted.
7. Why are realized seasonal weather features unsuitable for a pre-season forecast?
8. Which hashes should a reproducible emulator artifact retain?
9. How can positive skill coexist with promotion failure?
10. What evidence would be required before using an emulator for an actual farm decision?

Answers are in Appendix E1. Chapter 10 examines evaluation protocols and the difference between simulator evidence and field outcomes in more depth.

## Source notes

The displayed benchmark metrics are transcribed, not independently recomputed here. Readers should treat the JSON artifacts as the source of record and inspect their metadata before drawing conclusions. Repository code snippets are extracted by the publishing tool from the checked-in implementation, so line ranges and source hashes are regenerated when the book is built.


Implementation details are in `farm_twin/emulator/fast_twin.py`; the two measured results are in `docs/benchmarks/real_aquacrop_fasttwin_50_181.json` and `docs/benchmarks/d1_year_blocked_aquacrop_fasttwin_20_181.json`. D1 requirements and current NOT PROMOTED decisions are recorded in `docs/model_decisions.md`, `docs/spec_digest.md`, and the 2026-12-13 section of `docs/UPDATE_LOG.md`. Values in this chapter are copied from those artifacts and were not rerun during writing. Lab inputs are synthetic. Neither benchmark contains field outcome validation.

The preliminary and year-blocked benchmarks are different experiments with different sample counts, splits, and purposes. Do not combine their scores into a single model result. Each JSON stores its own metadata and execution hashes. The report records no pilot field observations, so every yield metric here concerns the simulator's generated targets only.

## Further reading

For statistical background, consult a primary reference on split conformal prediction and inspect the assumptions behind exchangeability and finite-sample coverage. For emulator engineering, compare the reference simulator and candidate over identical, season-blocked inputs. These readings complement the project artifacts; they do not replace the project’s own promotion criteria or provide field evidence for this model.


Read the benchmark JSON manifests and verify their data, simulator, prior, code, seed, split, and timing fields. Inspect the held-out season lists and feature timing before interpreting any score. Compare the emulator with a multiplier baseline under identical folds, then review the promotion gate's coverage, physical-sanity, and range results. Do not infer current deployment status from an old reproduction script or a demo chart; use the latest benchmark artifact and final report. Chapter 10 develops these evaluation principles for the whole project.

The evaluation chapter next examines the broader risk of temporal, spatial, and target leakage. When reproducing a benchmark, first verify the current simulator package hash and input manifest; a fresh run may differ if library versions or data files changed. Preserve the old artifact and write a new result rather than updating historical numbers in place.
