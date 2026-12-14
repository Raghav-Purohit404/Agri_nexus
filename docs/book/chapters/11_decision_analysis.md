# 11 — Decisions under uncertainty: choose actions, not predictions

## What you will learn

The goal is to make the chain from uncertain evidence to action legible. A farmer should be able to see what changes if a weather assumption, price scenario, or risk preference changes. The decision service should preserve alternatives and rejected options rather than returning only a single optimum. This gives a human reviewer enough context to contest an assumption before an intervention is approved.


This chapter connects probabilistic model outputs to farm decisions. You will distinguish prediction from prescription, represent actions and consequences explicitly, calculate expected utility and downside risk, understand conditional value at risk (CVaR), and evaluate whether an additional measurement is worth its cost through value of information (VOI). Worked examples show how a high expected return can conceal a loss-prone strategy and why a soil test is valuable only when its result can change a feasible action. Two labs implement an empirical lower-tail CVaR and a two-state expected-value-of-sample-information calculation. The chapter keeps numerical recommendations in a tested decision service rather than delegating arithmetic to an assistant. It also connects utility to sustainability constraints and records why a model’s uncertainty may not be reduced to a single confidence score.

## Prerequisites

Keep units consistent across each payoff matrix. If one action has total farm revenue and another has per-hectare margin, a numerical comparison is invalid until areas and costs are reconciled. Similarly, probabilities must refer to mutually exclusive and collectively exhaustive states at the chosen level of aggregation. These checks belong at the input boundary before the mathematical kernel runs.


You should understand distributions, quantiles, scenario outputs, and the evidence ladder from Chapters 6 and 10. Each decision alternative must be feasible under explicit land, water, labor, and capital limits. An outcome is a consequence such as net cash flow, yield, water use, or soil change under one action and one uncertain state. Utility converts consequences to a preference scale; it is not automatically equal to rupees, kilograms, or a model score.

The toy labs use arrays representing equally weighted scenarios. Real decision analysis needs defensible scenario probabilities or robust alternatives that do not require precise probabilities. Do not use Monte Carlo frequencies as probabilities unless the sampling design justifies that interpretation.

## Labs in this chapter

Lab 11.1 uses a deliberately explicit discrete definition rather than a library function whose percentile interpolation may differ. Lab 11.2 uses rows of a likelihood matrix to represent the signal distribution conditional on each state. Its payoff matrix uses actions as rows and states as columns. Read these dimensions carefully before calculating; shape-compatible transpositions can still encode the wrong model.


**Lab 11.1 — Empirical lower-tail CVaR.** Given finite equally weighted returns and a confidence level, calculate the mean of the worst `ceil((1-alpha)N)` returns. Reject empty, non-finite input and invalid levels.

**Lab 11.2 — Expected value of sample information.** For a finite prior over states and a signal likelihood table, compute optimal expected value after observing the signal minus optimal value before observing it. Validate normalization and reject impossible signal events. This is gross EVSI; subtract a configurable acquisition cost outside the pure kernel.

Both labs use synthetic numbers. The split among prior, signal, action, and payoff must be visible in the inputs; the function must not quietly infer missing probabilities. Their checkers require starter failure, private-reference success, and mutant rejection.

## Chapter in brief

A good interface surfaces uncertainty and model warnings with the action comparison. It also identifies the binding constraint, units, and the effect of relaxing that constraint. If a result changes sharply when a weakly supported assumption shifts slightly, that sensitivity is itself decision-relevant information and should be shown to the reviewer.


The decision outputs should be treated as conditional analyses: given these inputs, this utility, and these constraints, the calculation prefers this action. That wording is precise and useful. It avoids implying that an algorithm has discovered an objectively best plan independent of the owner’s goals, available resources, and tolerance for downside.


A decision selects an action to maximize a stated utility while respecting constraints. Expected utility captures probability-weighted outcomes, while CVaR exposes lower-tail exposure. Robustness and sustainability may require hard constraints in addition to financial objectives. VOI measures how much a decision could improve if information were observed before action, not the intrinsic value of data. Gross information value is compared with sampling, delay, and implementation costs. When model uncertainty is poorly supported, display that limitation and avoid precise optimization outputs. A recommendation should expose alternatives, assumptions, predicted consequences, uncertainty, feasibility checks, and approval requirements.

## Formal decision problem

Let $a$ denote an action, $s$ an uncertain state, and $u(a,s)$ the utility from taking action $a$ when state $s$ occurs. With probabilities $p(s)$, the expected-utility rule selects

$$a^* = \arg\max_{a\in\mathcal{A}} \sum_s p(s)u(a,s)$$

where $\mathcal{A}$ contains only feasible choices. This rule is meaningful only if the utilities encode the decision maker’s preferences and the probabilities are credible enough for the decision. For a small property, actions may be crop and irrigation plans; states may encode uncertain rainfall, water availability, market price, or crop response. If several objectives cannot be credibly monetized, retain them as explicit constraints or present a Pareto set rather than hiding subjective weights.

A farm-wide decision is coupled. Allocating more water to one plot reduces water available elsewhere; a solar array changes land use and energy cost; a crop rotation changes future soil and disease pressure. The action vector therefore spans property-level allocations, not independent recommendations per plot. A plot-specific ranking can be infeasible or harmful when combined across plots.

Expected value can also conceal tail risk. Consider two strategies with the same mean net return but different downside. A household with limited reserves may rationally prefer the lower-variance strategy, even if a risk-neutral investor would not. Risk preference should be declared by the decision owner, and a system must not infer it from demographic stereotypes.

## Tail risk and CVaR

For a loss random variable $L$, value at risk at level $\alpha$ is a quantile of the loss distribution. CVaR, also called expected shortfall under suitable continuous distributions, summarizes average loss in the tail beyond that quantile. FarmTwin’s lab defines a discrete empirical lower-tail CVaR for returns: sort scenario returns ascending and average the worst $k=\lceil(1-\alpha)N\rceil$ values. Explicitly stating this finite-sample convention avoids ambiguity when losses have atoms or ties.

For returns, a more positive lower-tail value is preferable. For losses, the sign convention is reversed. Never report “CVaR” without stating whether the underlying variable is return or loss, the tail direction, level, weighting, and empirical convention. If scenarios have unequal probability, use a weighted quantile and weighted tail mean; do not repeat rows as a covert weighting mechanism.

CVaR is not a substitute for physical constraints. A plan with an attractive lower-tail profit may still violate sustainable groundwater extraction, minimum soil cover, or a legal water limit. Those should be hard feasibility constraints or separately exposed trade-offs. Risk measures also depend on scenario support: an omitted drought cannot appear in the computed tail, however carefully CVaR is calculated.

## Worked example: mean versus downside

Suppose, purely illustratively, plan A yields net returns of INR 60,000 in each of four equally weighted scenarios. Plan B yields INR 100,000, INR 90,000, INR 80,000, and INR 0. Both have average return INR 60,000. At a 75% confidence level, the discrete lower-tail convention averages the worst one scenario: plan A has lower-tail return INR 60,000 and plan B has INR 0. A household with a minimum reserve constraint could reject plan B, although the mean is identical. These are teaching numbers only; they are not price data or project assumptions.

The example also shows why choosing a tail level is a value judgment. At another alpha, the tail includes a different number of scenarios. A property owner, lender, or public program may care about different loss horizons and reserves. Report a sensitivity curve over plausible levels and explain its meaning rather than selecting the most favorable one.

## Value of information

Suppose a decision maker chooses an action before observing an uncertain state. Without additional information, the best expected utility is $\max_a \sum_s p(s)u(a,s)$. A signal $z$ from a proposed test has likelihood $p(z|s)$. After observing $z$, Bayes’ rule gives $p(s|z)$, and the action can be selected again. Expected value of sample information is

$$EVSI = \sum_z p(z)\max_a \sum_s p(s|z)u(a,s) - \max_a \sum_s p(s)u(a,s).$$

Under a coherent probability model and the option not to act on information, EVSI is nonnegative. Net VOI subtracts acquisition, delay, interpretation, and implementation costs. The calculation assumes the test’s likelihood model is credible. If sensor error, laboratory bias, or sampling representativeness is unknown, the computed VOI is conditional on those assumptions and should be presented as such.

Consider a fully synthetic EVSI example. There are two states, dry and wet, each with prior probability one half, and two actions, conserve water or use the higher-input plan. Suppose payoffs are [8, 2] for conserve across dry/wet and [0, 10] for the higher-input plan. Without a signal, each action has expected payoff 5, so the best prior value is 5. A binary test is correct with probability 0.8 in either state. Each test outcome has probability 0.5; after a “dry” signal the posterior is 0.8 dry and 0.2 wet, making conserve worth 6.8 and the higher-input plan 2.0. After a “wet” signal, the posterior reverses; the higher-input plan is worth 8.0 and conserve 3.2. The expected informed value is therefore 0.5×6.8 + 0.5×8.0 = 7.4, giving gross EVSI 2.4 payoff units. This does not mean the test is worth INR 2.4: the payoffs were unitless teaching values, and costs and error model quality remain outside this illustration.

A test can have high information value but no decision value if all plausible results lead to the same action. Conversely, a moderately accurate soil or water analysis can matter when it changes irrigation, crop, or amendment decisions near a constraint boundary. This is why “more data” is not inherently useful: information is valuable when it changes a decision in a way that improves outcomes enough to justify its cost.

## Sequential and adaptive decisions

Any trial should be designed so that information gained is interpretable. If treatment assignment is confounded with plot location, a yield difference may reflect soil variation rather than the treatment. Small-scale experiments can still be useful, but randomization, blocking, measurements, and prior stopping rules should match the practical constraints and protect the farm from unacceptable risk.


Some interventions reveal information while changing the system. A small irrigation trial, for example, may improve the estimate of infiltration while also consuming water and affecting yield. This is a dual-control problem: the action has immediate consequences and information value for future actions. A simple static optimizer may miss that benefit. Any adaptive experiment should have a written protocol, safety boundary, approval, observation plan, and stopping rule.

The digital twin must keep predicted outcomes, observed outcomes, and action records distinct. A predicted yield is not an observation; an irrigation recommendation is not proof the action occurred. After approval, record the executed amount, date, operator-reported deviations, and measurement provenance. The eventual analysis compares outcomes under a stated counterfactual, not by overwriting a previous prediction with the measured result.

## Alternatives and trade-offs

When outcomes are difficult to monetize, a dashboard can show a frontier of nondominated alternatives: no other feasible plan improves one displayed objective without worsening another. The owner can then select among trade-offs explicitly. The frontier does not eliminate value judgments, but it keeps them visible and avoids pretending a chosen coefficient is a scientific constant.


| Method | Useful when | Main caveat |
|---|---|---|
| Expected utility | Probabilities and utility are defensible | Sensitive to both assumptions |
| Mean–variance | Smooth, roughly symmetric return uncertainty | Can misrepresent skewed farm losses |
| CVaR | Lower-tail protection matters | Tail depends on scenario support and level |
| Robust optimization | Probability estimates are weak | Conservatism depends on uncertainty set |
| Pareto analysis | Multiple objectives resist monetization | Produces a choice set, not one answer |

These methods can be combined, but their semantics must stay distinct. For example, maximize expected net present value subject to water and soil constraints, then display CVaR as downside context. If instead a weighted sum blends revenue, water, carbon, and equity, publish the weights and sensitivity because those weights encode priorities.

## Limitations and unresolved questions

A decision kernel can be mathematically correct while returning a misleading choice because the action set omits a practical option, probabilities are poorly calibrated, or costs are stale. It can also optimize precisely against a misspecified objective. Human review is therefore needed for assumptions and consequences, even though numerical computation itself must remain deterministic and testable.


The lab’s scenario probabilities and payoffs are synthetic. In a real farm decision, yield distributions, prices, input costs, water availability, risk tolerance, and test accuracy require dated, provenance-bearing inputs. The project rules prohibit hard-coded tariffs and market prices; missing values should produce a clear missing-data error, not a fabricated financial result. A risk score based on simulator scenarios should not be presented as a calibrated real-world loss probability without field evidence.

CVaR estimation is unstable with few independent scenarios, especially when tails are generated by a model with uncertain parameters. Scenario weighting, dependence, and common weather across plots matter. Decision analysis should preserve joint scenarios for correlated plot outcomes; independently sampling each plot’s drought would understate property-level risk. In future whole-property optimization, use common weather and market scenarios across plots where they represent shared conditions.

## Build-yourself labs

In Lab 11.1, sort the returns by hand and calculate the specified number of worst outcomes. Check that a constant vector returns that constant, and that increasing the confidence level changes the tail count according to the contract. Discuss why a finite sample at a chosen alpha can make the result jump discontinuously.

In Lab 11.2, use two states and two actions. Build a signal that is informative but imperfect, enumerate the joint probabilities, calculate posterior probabilities per signal, and compute both with-information and without-information values. Verify that an uninformative signal has zero gross EVSI and that an impossible signal is rejected. Add a cost only after the pure gross-information value has been computed.

Both exercises expose assumptions through input arrays. In a real application the kernel should receive already validated probabilities and payoff units from domain services; it must not look up market prices or silently assume that observations are independent. The exercise is about decision mathematics, not field measurement quality.

## Common mistakes

The risk preference belongs to the authorized decision maker, which may be a household or an organization with explicit policy. Where preferences differ among stakeholders, show the consequences across preference settings or identify the authorized governance rule. Do not infer willingness to accept losses from location, income, age, or other personal attributes.


- Treating the highest expected yield as the best action without costs or constraints.
- Confusing a return tail with a loss tail or omitting the sign convention.
- Reporting CVaR without alpha, weighting, and empirical quantile convention.
- Treating simulator frequencies as calibrated real-world probabilities.
- Counting information as valuable even when it cannot change an action.
- Omitting test cost, delay, or implementation friction from net VOI.
- Optimizing plots independently despite shared water, labor, or capital.
- Hiding value judgments inside unexplained weighted sums.
- Calling an unapproved recommendation an executed intervention.
- Overwriting a prediction with the later observation.

A further mistake is calculating VOI from a perfect test when the proposed test is noisy or biased. Information quality must come from validation evidence appropriate to the measurement process. If that evidence is unavailable, run a sensitivity analysis over plausible likelihoods and label it conditional rather than presenting a single precise benefit.

## Key takeaways

The entire calculation should be reproducible from versioned assumptions and outputs. Store the scenario manifest, probability model, payoff units, constraint set, objective version, and calculation software version. A later change to any of these inputs creates a new decision artifact rather than mutating the evidence behind a previously approved action.


- A prediction describes possible outcomes; a decision selects a feasible action under preferences and constraints.
- Expected utility, tail risk, and sustainability constraints answer different questions.
- State the tail convention when reporting CVaR.
- Information has decision value only when it can change the chosen action and improve expected utility.
- Gross EVSI must be compared with sampling cost, delay, and implementation cost.
- Shared farm resources require joint property-level scenario analysis.
- Recommendations, approvals, interventions, observations, and evaluations are separate records.

A useful decision service returns its alternatives and assumptions along with the preferred action. When evidence is weak, it should say which input is missing and how that uncertainty affects the decision. That is more useful than a confident single-number recommendation whose value assumptions are invisible.

## Study questions

1. Why is a high expected yield not automatically the best farm plan?
2. State the discrete empirical CVaR convention used for returns in this chapter.
3. How do return-tail and loss-tail sign conventions differ?
4. Derive EVSI for a two-state, two-action example.
5. Why is gross EVSI nonnegative under the assumptions given?
6. Give an example where a measurement is informative but has zero decision value.
7. Why must joint weather scenarios be shared across property plots?
8. Which decision preferences should the system expose rather than infer?
9. Why does simulator-derived CVaR not by itself estimate actual farm downside?
10. How should an actual intervention be represented for future learning?

Answers appear in Appendix E1. Chapter 12 describes the API and service boundaries that keep this mathematics deterministic and auditable.

## Source notes

This chapter provides mathematical foundations; it does not claim that the current repository offers a complete whole-property optimizer. Interfaces and code maturity should be checked against the module-level status and tests. Likewise, the displayed synthetic outcomes are only teaching values and must never be entered as measurements, prices, or calibrated state priors.


The Farm Twin source includes a CVaR-oriented optimization table under `farm_twin/coach/data/cvar_table.csv`, value-of-information interfaces under `farm_twin/voi/`, and optimization problem definitions under `farm_twin/optimization/`. The lab examples are original synthetic teaching cases. No current market, tariff, subsidy, or farm price is asserted by this chapter. Check the current optimization service before treating any interface as an operational recommendation engine.

The EVSI equation is a finite-state decision-theory identity derived from Bayesian updating and expected utility. The text describes its assumptions directly. Numerical examples use invented round values only as explicitly marked illustrative arithmetic; they are not measurements, priors, forecasts, or price assumptions for the pilot property.

## Further reading

For additional study, examine how risk measures behave under discrete distributions and how Bayesian experimental design depends on a signal model. Compare a probabilistic analysis with a robust analysis over a set of plausible priors. When both lead to the same action, the decision may be robust to probability uncertainty; when they diverge, the probability assumptions deserve focused review.


Study decision analysis texts on expected utility, robust decision making, and Bayesian experimental design. For the project, read `farm_twin/voi/README.md`, `farm_twin/optimization/README.md`, and the decision and provenance constraints in `docs/spec_digest.md`. Inspect the API contract to see how a missing parameter should be surfaced. A sound VOI calculation begins with the decision and measurement error model, not with a generic claim that additional sensing is always beneficial.



A practical VOI study starts by writing a decision table before a sampling protocol. List actions, plausible states, consequences, and the current feasible choice. Then ask what the proposed observation can discriminate. A laboratory test might distinguish saline from non-saline water, but a useful likelihood model needs performance evidence across the relevant concentration range and sample handling process. If the analysis method has detection limits or systematic bias, those characteristics belong in the observation model. A label such as “high accuracy” is not enough to parameterize $p(z|s)$.

The sampling unit matters as much as the test method. A single soil core can be a poor proxy for a heterogeneous plot. Composite sampling, depth selection, timing, and plot boundaries determine what the reported laboratory value represents. The decision analysis should not use a narrow laboratory standard error as if it represented plot-wide uncertainty. Measurement repeatability, spatial representativeness, and parameter relevance are different uncertainty sources. A soil test might be measured precisely at one point while remaining weak evidence for the whole plot.

The timing of information also affects its value. A report returned after sowing may not influence crop choice, even if the same test would have been valuable earlier. A late reading may still affect irrigation or amendment timing. In the model, the decision stage and deadline should constrain which actions remain available after each possible signal. A theoretical EVSI that assumes every action can still be changed overstates value when procurement, labor, or rainfall has made an option infeasible.

Sensitivity analysis helps identify where better information could matter. Vary the state prior, test sensitivity and specificity, price scenario, and cost of delay over defensible ranges. If the preferred action never changes, the specific test has little decision value under those assumptions. If it changes frequently, report the boundary conditions and consider whether a modest pilot or independent validation of the test could reduce uncertainty. A sensitivity range is not a probability interval unless the range itself has a probabilistic interpretation.

Finally, VOI should be evaluated at the level of the full property where resources are shared. A measurement on one plot may redirect water or capital from another plot, changing both outcomes. A property-level scenario should preserve common weather, market, and pumping conditions. Independent plot draws create an artificial world in which every plot receives unrelated rainfall and prices, usually understating correlated downside. The decision artifact should state which uncertainties are shared and which are plot-specific.
When applying these ideas, ask the property owner what downside matters, what resources cannot be exceeded, and what action could follow from each plausible measurement. Preserve that discussion as a versioned decision assumption, with consent and review where appropriate. The mathematics can compare alternatives; it cannot choose whose values should govern the farm.
