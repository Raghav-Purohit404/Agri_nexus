# 22 — Experimental design and PlotPure

## What you will learn

The chapter's central discipline is matching a proposed measurement to both the uncertainty one wants to reduce and the decision one hopes to improve. EIG can favor a measurement that is informative about parameters but irrelevant to the available management choices. EVSI makes the decision connection explicit, although it still depends on a defensible utility function and cost model. Spatial support adds another layer: the satellite observation may cover a mixture of plot and surroundings. The included examples teach numerical structure, while real use requires sensor characterization, spatial registration and independent ground observations.

This chapter connects uncertainty to the choice of the next measurement. It derives expected information gain and expected value of sample information, explains greedy sequential design, and treats remote-sensing pixel support explicitly for plots smaller than a nominal Sentinel-2 pixel. It also separates spectral unmixing from crop inference and distinguishes a synthetic geometry test from satellite validation.

## Prerequisites

Expected information gain involves integrating over unknown parameters and possible observations, so Monte Carlo error is part of the result. Readers should distinguish the posterior distribution from point estimates and understand that a covariance matrix describes only selected second-order structure. Raster operations also require explicit coordinate reference systems: areas and distances computed in degrees are not metric quantities. Pixel footprints, plot boundaries and sensor response should be compared in a suitable projected system, while the original geographic coordinates remain available for provenance and display. Uncertainty from georegistration can be as consequential as spectral noise for a very small plot.

Read Chapters 11, 18, 19 and 20. You need Bayes' rule, expected utility, covariance, simple optimization and a working understanding of raster pixels and coordinate reference systems.

<!-- section note -->

For the geometry examples, keep the original CRS and transform coordinates explicitly into a suitable projected CRS before metric operations. Validate polygons and document any repair. Do not use a screenshot or display coordinate as a geographic measurement.

## Labs in this chapter

Lab 22.1 enumerates a small finite EIG example so the posterior update and expected score can be checked directly against the candidate outcomes. Lab 22.2 evaluates uncertainty propagation for a linear mixture model, including conditioning and residual diagnostics. The examples use synthetic inputs and test mathematical implementation contracts. They do not choose a real farm assay, estimate plot cover from Sentinel imagery, establish the sensor point-spread function or validate a measurement utility. A successful lab is a prerequisite for safer software changes, not evidence that the project's PlotPure research hypothesis is supported.

Lab 22.1 enumerates a finite toy expected-information-gain problem. Lab 22.2 propagates pixel-mixing uncertainty through a linear unmixing model. Both use small synthetic arrays.

<!-- section note -->

Run Lab 22.1 and Lab 22.2 independently; both use tiny synthetic cases and should complete without a satellite provider or database service. Inspect intermediate weights, constraints and residuals rather than relying only on the final assertion. The fixtures do not represent a measured Jodhpur image.

## Chapter in brief

Sequential measurement design has both a statistical and an operational loop: rank feasible actions, obtain an observation, validate its provenance and quality, update the posterior, then recompute the next action. If an action is unavailable or its turnaround exceeds the decision window, its nominal information has little practical value. Design should account for destructive sampling, consent, travel, instrument reliability and opportunity cost. The spatial pipeline likewise needs explicit uncertainty at each transformation. A crisp polygon overlay can conceal uncertain boundaries or mixed support. Quantitative design outputs should therefore expose assumptions and uncertainty rather than return an unexplained ranking.

Experimental design asks which feasible observation is most useful given current uncertainty and the downstream decision. Information gain measures expected reduction in parameter uncertainty, while EVSI measures expected improvement in a decision after seeing a measurement. These objectives can rank different actions. PlotPure addresses the spatial-support mismatch between a small plot and a much larger satellite pixel by modeling pixel mixtures and geometry rather than pretending every pixel is plot-pure. Mixed-pixel unmixing is an experimental/research component and requires endmember, point-spread, atmosphere, temporal and uncertainty assumptions. A mathematically successful toy NNLS fit does not validate crop-cover estimates from a real scene.

## Expected information gain

Let $\theta$ be uncertain model parameters, $a$ a candidate measurement action, and $Y_a$ its potential outcome. Expected information gain is mutual information, $\mathrm{EIG}(a)=\mathbb E_{\theta,Y_a}[\log p(\theta|Y_a,a)-\log p(\theta)]$. It measures expected posterior change in nats when logarithms are natural. A lower-bound estimator can substitute an approximate conditional posterior density, but its numerical reliability depends on the quality of that density and Monte Carlo sample size.

In a finite candidate problem, enumerate posterior parameter draws, simulate each candidate outcome conditional on each draw, and estimate the expected log-density contrast. Use common random numbers when comparing candidates if justified, report Monte Carlo error, and verify the estimator on a toy case with an analytic solution. A greedy policy selects the best next action, updates the posterior after observing it, and repeats. Greedy selection is a heuristic; it is not generally globally optimal under interactions or budget constraints.

## EVSI and feasibility

The utility scale and decision set must be stated before interpreting EVSI. If the utility function omits water sustainability, downside risk or implementation constraints, an apparently valuable measurement can optimize the wrong objective. Measurement cost should include laboratory fees, staff time, delay and any harm from sampling. A decision may also be robust to a range of observations; in that case additional information can have little decision value even when it changes the posterior. Sensitivity analysis over plausible costs and utilities is often more honest than a single ranking based on uncertain economic assumptions.

Information is not the same as value. For action $a$ and decision $d$, current expected utility is $U_0=\max_d \mathbb E_\theta U(d,\theta)$. After measurement, expected utility is $U_a=\mathbb E_{Y_a}[\max_d \mathbb E_{\theta|Y_a,a} U(d,\theta)]$. EVSI is $U_a-U_0$, before measurement cost. A low-cost observation with moderate information may be more valuable than an expensive, highly informative assay. Measurement availability, delay, reliability, staff time, consent and operational constraints belong in the feasible-action set.

Do not use an LLM to invent EIG scores. The posterior service and tested Monte Carlo implementation compute scores; a language model may explain documented inputs and limitations. Report assumptions and uncertainty, and allow the system to say that no candidate is sufficiently valuable or supported.

## Pixel support and mixed observations

A satellite pixel is an areal measurement with a spatial response function, not a point observation at the plot centroid. If a plot is smaller than one nominal pixel, a pixel can contain plot cover, neighboring land, bare ground, roads, shadows, and sensor point-spread contributions. The plot-to-pixel overlap is affected by the exact geometry and georegistration. A pure-pixel rule should therefore be verified rather than assumed; zero pure pixels is a possible and important result.

A linear mixture baseline writes observed spectrum $y_p\approx E a_p+\epsilon_p$, where $E$ contains endmember spectra and $a_p\geq0$ are abundances. Nonnegative least squares estimates coefficients under a specified spectral model. If one additionally constrains abundances to sum to one, that is a different optimization problem and must be stated. Real reflectance can depart from linear mixing due to multiple scattering, illumination, atmospheric correction, phenology and soil background. Endmember uncertainty must be propagated, not hidden by fitting a single fixed matrix.

PlotPure's intended chain separates geometry/rasterization, point-spread weights, spectral indices, temporal prior, mixture operator, uncertainty and downstream observation assembly. Each boundary can be unit-tested using controlled arrays, but remote-sensing validation needs real co-registered scenes and ground measurements. The current HALO PlotPure modules remain stubs; project readiness notes record only a synthetic uncertainty plumbing hook, not an operational satellite product.

## Uncertainty propagation

Uncertainty in endmember spectra, atmospheric correction, pixel registration, plot geometry, sensor noise and model mismatch should be tracked separately where possible. A covariance matrix assumes a particular linear or locally linear approximation; it may understate uncertainty when the solution is constrained at zero or when endmembers are nearly collinear. Bootstrap or Monte Carlo procedures can represent some nonlinear effects, but only if their input distributions are evidence-based. Report residuals and condition numbers alongside estimated proportions. If the model is ill-conditioned, a narrow interval from an optimizer is not credible evidence of precise cover fractions.

If a cover estimate is $\hat c=h(y,E,g)$ with spectrum $y$, endmembers $E$ and geometry $g$, uncertainty arises from measurement noise, endmember variability, geometry error and model discrepancy. A local first-order approximation uses a Jacobian covariance propagation, $\Sigma_c\approx J\Sigma J^T$, but nonlinear or constrained estimators may need posterior sampling or bootstrap that resamples appropriate blocks. Repeated pixels from one acquisition are spatially correlated; resampling individual pixels may understate uncertainty.

An observation store should retain value, sigma, modality, time, source and provenance. A satellite-derived cover value is MODEL_PREDICTED or ESTIMATED, depending on the declared method; it must not be relabeled MEASURED simply because the reflectance pixels were measured. The predicted cover remains distinct from the source imagery and from simulator output.

## Alternatives

A useful baseline is often to compare no new measurement, the cheapest direct assay, and the proposed remote observation. Decision analysis can also use robust or minimax regret criteria when probabilities are weakly supported. For spatial attribution, compare plot-pixel intersection weighting with a simpler neighborhood average and with no satellite feature at all. These alternatives clarify whether added complexity improves the target decision. More sophisticated inference should be adopted only when it changes a relevant result on held-out evidence or materially improves uncertainty characterization at an acceptable cost.

| Method | Strength | Limitation | Appropriate use |
|---|---|---|---|
| EIG | Measures expected information about parameters | May ignore decision relevance and cost | Identifiability-focused sampling |
| EVSI | Tied to decision utility | Requires a defensible utility model | Action-oriented measurement planning |
| Greedy sequential design | Simple and interpretable | Can miss interaction/global optimum | Small staged measurement budget |
| Pure-pixel selection | Transparent when valid pixels exist | May select none for sub-pixel plots | Larger homogeneous fields with verified support |
| Linear unmixing | Fast, inspectable baseline | Simplifying spectral mixture assumptions | Controlled baseline and diagnostic |
| Temporal model | Uses seasonal structure | Can reinforce prior bias under shift | Repeated acquisition with ground checks |

## Common mistakes

Do not equate high EIG with high decision value, or rank actions without feasibility and cost. Do not treat a pixel value at the plot centroid as a plot measurement. Avoid doing area calculations in longitude/latitude degrees, ignoring georegistration uncertainty, or clipping negative unmixing coefficients without reporting the constraint. Do not call a synthetic mixture test a satellite validation. A low residual is insufficient if the endmembers are not identifiable or the spatial response is misspecified. Never tune an OOD threshold on test labels; preserve season and field blocks when evaluating remote-sensing features.

- Ranking measurements by EIG alone when cost or decision value matters.
- Treating a greedy policy as a global optimum.
- Treating a pixel center or map screen position as plot geography.
- Assuming a sub-pixel plot has a pure satellite pixel.
- Forcing mixture weights to sum to one without declaring the model.
- Treating synthetic endmembers as validated spectra.
- Reporting a posterior mean without propagated support uncertainty.

## Key takeaways

EIG quantifies expected information under a model; EVSI connects observations to specified decisions. Sequential selection is generally a heuristic and must respect real operational constraints. For small plots, remote sensing is a mixed-support observation whose geometry and response function matter. Uncertainty includes registration, endmember, noise and model terms, not only optimizer covariance. Synthetic labs provide implementation checks only. A defensible PlotPure result needs co-registered independent data, appropriate baselines, blocked evaluation and uncertainty analysis.

- EIG measures parameter information; EVSI measures decision improvement.
- Feasibility and cost affect which action can be selected.
- Pixel support and plot geometry matter for small fields.
- NNLS is a baseline under explicit linear-mixture assumptions.
- Satellite-derived plot cover remains an inferred value with uncertainty and provenance.
- HALO design and PlotPure algorithms are currently stubs.

<!-- section note -->

The intended output of design is a justified next action with uncertainty and constraints, not a spurious precision score. The best action may be to collect no new observation, improve existing measurement quality, or defer a decision until sufficient evidence arrives.

## Study questions

For each candidate action, write its outcome model, cost, turnaround, feasible conditions and downstream utility. Determine whether the ranking would change if the measurement has systematic bias or delayed delivery. For a mixed pixel, sketch the footprint relative to the plot and identify which neighboring covers contribute. Then list what information the toy lab tests and what remains unknown about a real satellite instrument. The goal is to distinguish a computed quantity from a validated measurement process and to identify evidence that could reverse the design choice.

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

The chapter's equations define standard decision and mixture-model quantities; they do not imply that the project has a calibrated observation likelihood. Real deployment would require documented sensor metadata, geometry, atmospheric treatment and ground reference measurements. The cited spatial product specifications and source materials should be checked for the exact acquisition and processing chain used in any future study. Do not infer accuracy from nominal pixel size or from a successful synthetic test.

The HALO design and PlotPure contracts are in `farm_twin/halo/design.py` and `farm_twin/halo/plotpure/`; their signatures and status are reproduced in Chapter 20. Current seam evidence and limits are in `docs/HALO_READINESS.md`. No real satellite scene or agronomic cover validation is claimed.

<!-- section note -->

The spatial-support discussion is conceptual until the project has image metadata, validated plot boundaries and co-located ground observations. Product pixel dimensions should not be mistaken for a complete sensor response model. Verify acquisition-specific details from the actual imagery provider.
