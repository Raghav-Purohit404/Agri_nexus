# 06 — Uncertainty: what a prediction does not know

## What you will learn

This chapter develops the probability language needed to reason about an uncertain farm simulation. You will distinguish variability in weather from uncertainty about soil and crop parameters, initial state, measurement, and model structure. You will read probability statements as conditional on stated assumptions, use Bayes' rule to update a prior with evidence, and carry distributions through a model rather than presenting a single number as certain. A worked Beta–Binomial example shows how a prior and a small synthetic sample combine. Then we connect Monte Carlo ensembles to quantiles, a probability of falling below a threshold, lower-tail CVaR, sensitivity, and variance attribution. You will learn why a confidence interval over a sample mean is not a prediction interval for a future season, why random row splits can exaggerate performance, and why reproducible seeds and data hashes belong with every simulation artifact. Two coding labs build empirical risk summaries and a balanced two-factor variance partition using synthetic values only.

## Prerequisites

You should know how to interpret fractions, averages, and a histogram. Familiarity with conditional probability helps, but every symbol is defined here. Chapter 5's provenance and uncertainty metadata are essential: a distribution is not an observed fact, and a prior is not a measured farm parameter. Bring the distinction between unknown and zero into the probability calculations. The scientific engine may be deterministic for fixed inputs while the decision remains uncertain because inputs, parameters, or future conditions vary. This chapter does not implement a new crop process or alter the HALO inference stubs; it explains the general uncertainty calculations and current Python foundations around them.

A small table of plausible outcomes is enough to follow the examples. Treat all invented values as teaching fixtures and keep them out of project inputs. Probability notation compresses a definition; it does not make the assumptions disappear. When a result seems counterintuitive, return to the sample space, conditioning event, and units before changing the calculation.

## Labs in this chapter

**Lab 6.1 — Empirical tail summary.** Given a toy vector of simulated outcomes, compute mean, linear quantiles, strict probability below a threshold, and a lower-tail CVaR under a precisely defined finite-sample convention. Tests verify quantile arithmetic, threshold semantics, and invalid input behavior.

**Lab 6.2 — Variance sources.** Given a synthetic balanced matrix with weather draws as rows and parameter draws as columns, partition population variance into weather, parameter, and interaction residual components using a two-factor sum-of-squares decomposition. Tests verify closure and additive behavior. Both labs are intentionally isolated: they do not write to the project database, change the scientific engine, or use real farm measurements. Each starter is tested to fail, a private reference implementation to pass, and a deliberately wrong version to fail.

The lab tests deliberately assert definitions that are easy to confuse: strict versus inclusive thresholds, empirical versus interpolated tails, and population versus sample variance. Read each README before coding. The checker verifies correctness against the public tests and a wrong implementation, but passing these toy tests does not validate the project's production uncertainty package or any farm prediction.

## Chapter in brief

Uncertainty is a structured description of what is unknown and how it affects a quantity of interest. Weather variability is often treated as aleatory for a forecast horizon; parameter and structural uncertainty are epistemic because evidence may reduce them. A Monte Carlo run samples explicitly versioned inputs, calls a deterministic simulator for each draw, and summarizes the resulting distribution. Bayesian updating combines a prior and a likelihood to produce a posterior, but only under the chosen model and evidence assumptions. Quantiles, threshold probabilities, and tail-risk summaries describe different aspects of the output and should not be collapsed into one confidence score. Evaluation must preserve seasons and fields, and predictions must be based only on information available at prediction time. Uncertainty summaries do not validate a model; they can quantify uncertainty around a model that is systematically wrong.

The practical output of an uncertainty analysis is not just a shaded interval. It includes the input distributions and their sources, the sample design, the simulator identity, a set of ensemble outcomes, diagnostic summaries, and a statement of what the analysis excludes. Without that context, a percentile has no stable interpretation across users or model versions.

## Three categories of uncertainty

**Aleatory variability** describes variation treated as inherent for the question at hand, such as the sequence of weather a future crop season may experience. It may be forecastable in the short term and not fully predictable at a longer horizon. **Epistemic uncertainty** describes incomplete knowledge: soil hydraulic parameters may be uncertain, the crop parameter set may be an unverified analog, or the model structure may omit a process. Better observations or experiments can reduce some epistemic uncertainty. **Decision uncertainty** arises when an outcome distribution is translated into a choice under objectives, constraints, and preferences. Even a well-estimated distribution does not determine whether a farmer should accept a water-intensive crop; that depends on water rights, liquidity, labor, and risk tolerance.

The categories are not properties of a column in isolation. The same historical weather series can be treated as a fixed replay for hindcast or as a sample from a broader climate distribution for planning. Soil test error is a measurement uncertainty; the spatial variability between sampled locations is another component. A parameter posterior may still be conditional on a structural model that is wrong. A clean uncertainty analysis states the conditioning assumptions and avoids implying that one source of uncertainty includes every other source.

A useful decomposition is:

$$
\mathrm{Var}(Y) = \mathbb{E}_{W,\theta}[\mathrm{Var}(Y\mid W,\theta)] + \mathrm{Var}_{W,\theta}(\mathbb{E}[Y\mid W,\theta]),
$$

with further terms when weather $W$, parameters $\theta$, prices, and model discrepancy are handled separately. The law of total variance is an identity; how its terms are estimated depends on the sampling design. Do not report a decomposition without explaining which factors were sampled and how interactions were attributed.

## Bayesian updating in a small example

Bayes' rule is

$$
p(\theta\mid D)=\frac{p(D\mid\theta)p(\theta)}{p(D)}, \qquad p(D)=\int p(D\mid\theta)p(\theta)\,d\theta.
$$

The prior $p(\theta)$ describes uncertainty before the current evidence, the likelihood $p(D\mid\theta)$ describes how the evidence would arise under a parameter value, and the posterior $p(\theta\mid D)$ is the updated distribution. It is conditional on the model, prior, likelihood, and data-quality assumptions. The denominator normalizes the distribution; it is also called the evidence or marginal likelihood.

For a fully worked synthetic example, suppose a generic Bernoulli event has unknown probability $p$, with a uniform Beta(1,1) prior. Imagine a toy sample of five trials with three successes and two failures. This is invented arithmetic for teaching and is not farm evidence. The binomial likelihood is proportional to $p^3(1-p)^2$. Multiplying by the prior density gives a Beta(4,3) posterior. Its mean is $4/(4+3)=4/7\approx0.571$. The raw sample fraction is 3/5=0.6. The posterior has not “corrected” the sample into truth; it combines a prior assumption and a small dataset and remains broad. If observations were dependent, selected, or measured with error, the simple binomial likelihood would be inappropriate.

For a crop parameter, the likelihood might compare a simulator output with measured yield while accounting for observation error and model discrepancy. But a yield likelihood is only scientifically meaningful if weather, management, harvest units, and plot identity are aligned. Priors should come from defensible information and retain uncertainty; a regional analog cannot be presented as a plot measurement. Hierarchical models can partially pool related plots, but pooling strength is determined by a model and data structure, not by a user-interface preference.

## Propagating uncertainty through a simulator

Let the simulator be $Y=f(W,\theta,M,S_0)$, where $W$ is weather, $\theta$ parameter draws, $M$ management, and $S_0$ initial state. A Monte Carlo ensemble samples the uncertain inputs and evaluates $f$ for each combination. The resulting empirical distribution can answer several distinct questions: expected outcome, median, interval, chance below a threshold, or lower-tail loss. Preserve the ensemble samples when they will be used in optimization; summary statistics alone can erase correlations and tail behavior.

Sampling design matters. Independent random samples are simple but may cover parameter bounds unevenly at modest run counts. Latin hypercube sampling stratifies each marginal range; Sobol sequences provide low-discrepancy coverage for suitable problems. Neither method repairs an unjustified range. The parameter bounds and distribution family must be sourced or labeled as elicited assumptions. Correlations among parameters and economic variables matter; sampling every input independently can create implausible combinations or overstate diversification.

Nested sampling can vary weather and parameter draws separately, then estimate the contribution of each factor. If there are $n_W$ weather scenarios and $n_\theta$ parameter sets, the simulation budget is roughly their product. Price draws may be added cheaply after physical simulation if the model can separate physical outputs from financial post-processing, but correlation between yield and price must still be represented when relevant. Common random numbers can make paired scenario comparisons less noisy by applying the same weather and parameter draws to alternatives.

The project's current `variance_decomposition` summarizes a balanced matrix and exposes an interaction residual. Its implementation estimates marginal contributions and rescales them to total variance; that is a specific heuristic, not a general causal attribution method. The second lab teaches a clearly defined two-factor ANOVA sum-of-squares partition on toy data. Do not describe the lab estimator as though it were the project's current production function; compare their assumptions and numerical definitions before using either in a decision.

```python path=farm_twin/uncertainty/propagation.py lines=47-61
# source excerpt extracted and hashed during PDF build
```

This excerpt validates matrix shape and finiteness, computes total and marginal variation, and leaves residual interaction visible. The method is designed for a balanced weather-by-parameter array. Unbalanced draws, missing cells, correlated sampling, or nested hierarchical uncertainty require other estimators.

## Intervals and tail risk

An ensemble quantile interval summarizes the distribution of simulated outcomes. A 5th–95th percentile interval is not automatically a 90% calibrated predictive interval. Calibration requires appropriate held-out observations and a split strategy that matches the intended deployment. In a farm setting, nearby plots or rows from one season are correlated. Randomly placing them into training and test sets can leak seasonal conditions and produce optimistic estimates. Block by season (and field or zone where relevant), and construct conformal intervals only from held-out seasons as the project rules require.

A probability statement needs a threshold and a conditioning context. “The probability of yield below 2 t/ha is 0.12” is incomplete unless it names the crop, plot, management, weather distribution, parameter set, simulator version, and horizon. The probability is the ensemble fraction below the threshold. It is not a guarantee that the true probability is exactly 0.12, especially if the simulator is not field-validated.

Conditional value at risk (CVaR) summarizes an average in a tail. For losses $L$, upper-tail CVaR at confidence level $\alpha$ is related to the conditional mean of losses beyond the $\alpha$-quantile, subject to a convention for atoms at the quantile. For profit outcomes, one may instead summarize the lower tail. Finite-sample conventions matter. Lab 6.1 explicitly averages the worst $\lceil(1-\alpha)N\rceil$ sorted outcomes; another convention may interpolate at the quantile or weight a boundary point fractionally. State the chosen estimator and sample size.

## Reproducibility and numerical care

Every stochastic operation should take an explicit NumPy `Generator`, not mutate a global random seed. Record the seed, code commit, simulator version and hash, input-data hash, prior/parameter-set hash, and sampling method. A seed alone is not enough if the generator algorithm, package version, or input ordering changes. Store raw ensemble draws or a durable reference to them when downstream optimization needs them. Record rejected or out-of-range samples rather than silently clipping unless clipping is an explicitly specified physical constraint.

Finite samples have Monte Carlo error. A mean can appear stable while a 5th percentile still changes materially. Bootstrap standard errors for both central and tail summaries, or increase the run count under a stated budget and convergence criterion. Re-running until a preferred result appears is not a convergence method. Report the achieved number of samples and the stopping rule. When a run is too expensive, reduce computation transparently or use a documented emulator with its own prediction uncertainty and validation gate.

## Alternatives and trade-offs

| Method | Strength | Limitation | Appropriate use |
|---|---|---|---|
| Single best-estimate run | Fast and easy to explain | Hides uncertainty and threshold risk | Debugging one deterministic configuration |
| Local sensitivity analysis | Shows response near one baseline | Misses nonlinearities and interactions | Screening small perturbations |
| Monte Carlo / LHS / Sobol | Propagates joint input distributions | Requires defensible distributions and compute | Scenario uncertainty and risk summaries |
| Bayesian posterior sampling | Updates parameter distributions from evidence | Conditional on prior, likelihood, and model adequacy | Calibration with aligned observations |
| Ensemble Kalman assimilation | Efficient sequential update for suitable state models | Gaussian/linear assumptions can be strained | Streaming observations with diagnostics |
| Bootstrap by season | Preserves season blocks in resampling | Limited by number and representativeness of seasons | Robustness under finite historical records |

No computational method can turn missing evidence into certainty. If only one observed season exists, a sophisticated posterior may still be weakly identified. Report what the data support and what remains prior-dominated.

Choose a method based on the question, not because a library implements it. A deterministic sensitivity sweep is often sufficient for debugging a parameter. A posterior is appropriate only when a likelihood and observations are defensible. Resampling seasons is useful for robustness but cannot generate information beyond the history. An ensemble emulator can save compute, but its approximation error must be added to the uncertainty story rather than ignored.

## Limitations and open questions

The present uncertainty package provides summary, variance, sampling, and weather-scenario foundations. These functions do not by themselves supply validated prior distributions for every Indian crop or soil. Weather bootstraps based on a short record cannot represent every climate tail; parametric generators require fitted statistics and checks against observed diagnostics. A probability interval can be narrow and wrong when model discrepancy is ignored or all scenarios share a biased equation.

The variance decomposition in the current implementation rescales marginal effects and residual interaction to close to total sample variance. That keeps a numerical partition but should not be confused with unique causal attribution, particularly under correlated inputs or nonlinear interactions. For decision-critical use, document the estimator and consider a design that can identify interaction effects. Parameter uncertainty and structural discrepancy remain distinct and should not be conflated into one arbitrary variance term.

An additional limitation is identifiability: different parameter combinations may yield nearly identical harvest totals. A posterior then reflects both data and prior geometry, while a single best fit hides that ambiguity. Repeated observations of internal states or contrasting management treatments can help distinguish mechanisms. Until those observations exist, communicate which parameters remain weakly informed and avoid narrow decision thresholds based on them.

## Build-yourself labs

Complete Lab 6.1 and Lab 6.2 from their README files. For Lab 6.1, check the worst-five-tail convention on values 1 through 100 at $\alpha=0.95$: the lower-tail mean is 3.0. Also verify strict threshold semantics; a value equal to the threshold does not count as below. For Lab 6.2, build an additive weather-plus-parameter matrix and verify that the interaction residual is negligible and the component sum equals the population variance. These are hand-checkable synthetic cases, not priors or farm outputs.

Run the dedicated checker for each lab after the tests: `python tools/book_labs_check.py lab6_1_tail_summary` and `python tools/book_labs_check.py lab6_2_variance_sources`. The checker executes each starter and expects failure, executes a private reference and expects success, and executes a deliberately wrong mutant and expects failure. It uses temporary copies so the private solution is not included in the public lab starter. Do not change the tests to make a flawed reference pass; investigate arithmetic, boundary definitions, and NumPy quantile conventions.

## Common mistakes

- Calling parameter ranges “priors” without stating their source or whether they are calibrated.
- Treating weather variability as the only uncertainty source.
- Reporting a quantile interval as calibrated without held-out seasons.
- Using independent samples where the inputs are correlated or physically constrained.
- Interpreting a narrow ensemble as evidence that the model structure is correct.
- Confusing standard error of a mean with spread of future outcomes.
- Reporting CVaR without stating loss/outcome direction, confidence level, and finite-sample convention.
- Using global random state or omitting run metadata and input hashes.
- Splitting rows randomly when the evaluation target is a new season or field.
- Describing a numerical variance partition as a causal explanation without design assumptions.

Another error is to compare probabilities computed under different ensemble sizes or definitions as though they had equal numerical precision. Tail estimates are especially unstable with few draws. Record the number of samples and Monte Carlo uncertainty, and do not imply that a probability such as 0.01 is well estimated from only a handful of simulations. The model's scenario range also limits what the estimate means.

## Key takeaways

- Every uncertainty statement is conditional on inputs, model, prior, likelihood, and scenario definition.
- Aleatory variability, epistemic uncertainty, and decision risk answer different questions.
- Bayesian updating combines prior and evidence; it does not turn assumptions into measurements.
- Monte Carlo propagates distributions, while quantiles and CVaR summarize different parts of the output.
- Reproducible ensembles require explicit generators, seeds, input hashes, model versions, and parameter-set versions.
- Season-blocked evaluation is needed to estimate transfer to new seasons; random row splits leak temporal structure.
- Sensitivity and variance attribution depend on sampling design and estimator assumptions.
- A model can be confidently wrong; uncertainty analysis does not replace validation.

A good report also includes the distribution plot or quantile table, states the direction of bad outcomes, and distinguishes input spread from numerical sampling error. When there is little evidence, a wide uncertainty range is informative. It can reveal that a decision needs a measurement, an experiment, or a robust strategy instead of another decimal place.

## Study questions

1. Define aleatory and epistemic uncertainty with one farm example each.
2. In the Beta(1,1) and 3-of-5 example, derive the Beta(4,3) posterior and its mean.
3. Why is a posterior conditional on the likelihood and model structure?
4. What is the difference between an ensemble quantile interval and a calibrated predictive interval?
5. Why can random splitting of daily rows exaggerate crop-model performance?
6. Explain the finite-sample lower-tail CVaR convention used in Lab 6.1.
7. What assumptions are required by the balanced matrix variance function?
8. Why can independently sampled weather, parameters, and prices produce implausible combinations?
9. What metadata are needed to replay an ensemble run?
10. Give an example of a narrow uncertainty interval around a biased model.

Answers are in Appendix E1. Chapter 7 moves from uncertainty representation to calibration: how parameters are estimated from aligned observations without claiming more than the data support.

## Source notes

The uncertainty implementation is in `farm_twin/uncertainty/propagation.py`, `sensitivity.py`, and `weather_scenarios.py`. Provenance uncertainty structures are in `farm_twin/core/provenance.py`. Evaluation split constraints are in the project rules and `farm_twin/ml/splits.py`; the edition's test and status artifacts record current implementation. The Beta–Binomial numbers are an explicitly synthetic hand calculation, and the labs' arrays are synthetic test data. No farm observations, crop priors, or climate parameters were fabricated for this chapter. The production variance implementation is summarized from its current source and is not endorsed as a general causal variance decomposition.

The public package has deterministic tests, while the lab environment uses small synthetic data to illustrate statistical definitions. Those evidence layers are intentionally separated. The chapter does not assert coverage or calibration for the uncertainty intervals generated by the current application. Any empirical calibration claim must be supported by a held-out season artifact and its evaluation protocol.

## Further reading

For foundations, study a probability text's sections on conditional probability, conjugate priors, posterior predictive distributions, and Monte Carlo error. For the project, read the model fidelity matrix and inspect the exact held-out-season rules before interpreting any predictive interval. Then compare the sensitivity and uncertainty code with the calibration backend contracts. Keep prior elicitation, calibration, prediction, and decision analysis as separate steps; Chapter 7 examines the calibration boundary and promotion evidence.

When reading formulas elsewhere, note whether the author uses variance with divisor N or N−1, whether CVaR is defined on losses or returns, and how probability mass at a quantile is handled. These conventions can change reported values in finite ensembles. Write the convention alongside the code and test it with a hand-calculated sample before applying it to a risk-sensitive optimization problem. Compare the synthetic lab output with the production summary function, identify differences, and cite the relevant source line. If an algorithm or assumption changes, amend its tests and chapter explanation together so future readers can reproduce the revised definition.
