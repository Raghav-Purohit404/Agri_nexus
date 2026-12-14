# 24 — Alternatives atlas

## What you will learn

System selection is a boundary-design problem. A platform can combine process models, statistical estimators, data services and decision tools without forcing them into one monolithic engine. The comparison should ask what each class models, what evidence it needs, how it handles uncertainty and whether its license and deployment constraints fit the product. A named framework may be mature software but still be unsuitable for a particular crop, region, scale or calibration workflow. The chapter provides a decision process, not a leaderboard of universally superior packages.

This chapter compares the Farm Twin's proposed architecture with farm-management software, pure machine-learning yield prediction, process-model pipelines such as DSSAT/APSIM, and general digital-twin platforms. The aim is to select a baseline and integration boundary appropriate to the decision, not to declare one class universally superior.

<!-- section note -->

A comparison is decision support for maintainers: it should reduce integration risk, expose missing evidence and make the consequences of a choice visible. The appropriate system can differ between a research prototype, a field pilot and a maintained service.

## Prerequisites

Read the project architecture and model-fidelity matrix before comparing candidate systems. Note which components are original, adapters, external services or unimplemented seams. Familiarity with crop-model inputs, data licensing and API boundaries helps avoid comparing a simulator with an entire decision-support product. An open-source license is not equivalent to unrestricted embedding: obligations and copyleft implications depend on how a package is used and distributed. Legal review is appropriate before deployment where license compatibility is uncertain.

Read Chapters 2, 12, 16 and 23. You should be able to distinguish data management, simulation, forecasting, optimization and decision support.

<!-- section note -->

Record the intended deployment environment, data sensitivity and responsible maintainer before scoring candidates. A library that works in a developer laptop may not be operable in an offline farm deployment or a regulated environment. These constraints belong in the requirements, not as afterthoughts.

<!-- section note -->

Record the intended deployment environment, data sensitivity and responsible maintainer before scoring candidates. A library that works in a developer laptop may not be operable in an offline farm deployment or a regulated environment. These constraints belong in the requirements, not as afterthoughts.

## Labs in this chapter

There is no executable package-selection lab. Instead, use the checklist to score one proposed component against requirements from an actual project work item. Record evidence links for supported crops, units, temporal resolution, calibration and validation, maintenance activity, license, data needs and integration cost. Mark unknown fields as unknown; do not fill them by inference from package names or marketing descriptions. A short evaluation memo based on a reproducible smoke test is preferable to an unsupported claim that a library is production-ready.

No algorithmic lab is needed. The exercise is to fill Appendix G's requirements matrix for one real deployment workflow before selecting architecture.

<!-- section note -->

A written evaluation can include a minimal import, one deterministic example, one malformed input, one boundary case and a runtime note. Record the exact version and platform so that another engineer can reproduce the result. Keep the experiment separate from any production pathway until reviewed.

## Chapter in brief

A practical architecture often uses a reference engine through a narrow adapter, keeps the project's state and provenance contracts stable, and tests the mapping at the interface. This allows a component to be replaced without changing scientific assumptions silently. Before selecting software, define the acceptance test and a known input-output case. For unavailable executables, preserve an explicit disabled integration boundary with version and license notes. Avoid automatic engine switching because it can produce discontinuities that users mistake for model behavior. Dependency maturity, scientific suitability and deployment fit are separate criteria.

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

An adapter should make units, crop calendars, weather conventions, soil profiles and management events explicit. It should also map model-specific outputs into a common domain representation without discarding detail that matters for validation. Differences in rooting depth, stress response, phenology or soil layering can make two engines disagree even when their APIs look similar. Keep reference fixtures for adapter inputs and outputs, record executable version and options, and preserve raw model output for diagnosis. A successful adapter smoke test demonstrates communication, not agronomic equivalence or model superiority.

DSSAT, APSIM, AquaCrop and other crop models differ in process representation, crop coverage, input conventions, licensing and validation evidence. Do not merge their source code without a licence review. Use a documented adapter that records executable version, input file hashes, environment, exit status and output parser version. When an external binary is missing, status is NOT RUN; silently substituting another crop model makes results incomparable.

Cross-simulator comparisons are audits, not interchangeable truth. Different outputs can reflect different model structures, parameterizations, calendars or boundary conditions. Align units, weather, initial soil water, crop cultivar, planting date and management before interpreting a residual. If the assumptions cannot be harmonized, report that limitation rather than claiming a consensus output.

## Choosing pure ML versus process models

The choice depends on the decision horizon and the evidence distribution. A process model can encode mechanisms and support scenario analysis but may require parameters that are unavailable or poorly calibrated. Pure ML may interpolate effectively in a data-rich domain while failing under climate or management shift. Hybrid residual models can inherit both strengths and errors, so evaluate against the best simpler baseline and track the conditions where the learned correction applies. If the training data do not cover a region, crop or intervention, uncertainty and refusal behavior are preferable to an unqualified point forecast.

A pure predictive model can outperform a process model for a narrow forecast if it has enough representative outcomes. Its validation should match deployment: hold out entire seasons, fields or regions as appropriate and avoid features unavailable at prediction time. A process model can support counterfactual interventions, but only to the extent its causal mechanisms and calibration are credible. Hybrid residual correction is a research step with a high evidence threshold; it should be compared with the best simpler baseline, not promoted from a random-row split.

The selection matrix should include data availability, explanation needs, uncertainty quality, cost, supported domain, intervention counterfactuals and maintenance. A measured workflow can be hybrid: a mature record system holds actual events; a process model projects water/crop state; a statistical calibration layer quantifies mismatch; and a decision optimizer evaluates constraints. Each boundary needs provenance and a fallback.

## Integration decision checklist

For every candidate, write down a small acceptance protocol: install from a pinned source, record license and transitive dependencies, run a smoke case, compare a golden input/output, test units and missing values, and measure runtime. Identify data provenance and whether any service sends farm information externally. Decide who maintains the adapter and how schema/version changes are detected. A component that passes all these checks can still be scientifically unvalidated; list that status explicitly. Revisit the decision when the target crop, deployment model or licensing context changes.

Before adopting a dependency, verify its current licence, release, platform support, input schema, test evidence, maintenance state and export path. Decide which system is authoritative for each value. Preserve raw exports and input hashes. Define what happens during provider downtime. Document a migration route so the farm’s data are not trapped in one vendor or one undocumented model artifact.

Operational simplicity can be a strong alternative. If a user only needs reminders or inventory, a full twin may add maintenance without decision value. Start from the decision and compare a minimum workflow against more complex options. Complexity is justified only when it changes a measurable outcome or captures a constraint that simpler systems miss.

## Common mistakes

Do not select a dependency by popularity alone or infer scientific fitness from a successful import. Do not compare tools with different data, tuning and validation effort. Preserve unavailable integration boundaries and record licenses. A smoke test checks communication, while an independent scientific comparison checks a different claim. Make both status and evidence visible.

<!-- section note -->

Avoid treating an integration checklist as a substitute for domain expertise. Some critical assumptions are scientific and require agronomists, soil scientists or geospatial specialists. A technically elegant adapter can still encode the wrong crop calendar or spatial support.

<!-- section note -->

Avoid treating an integration checklist as a substitute for domain expertise. Some critical assumptions are scientific and require agronomists, soil scientists or geospatial specialists. A technically elegant adapter can still encode the wrong crop calendar or spatial support.

<!-- section note 2 -->

Record why a candidate was rejected, not only which one was selected. Otherwise a future maintainer may repeat the same evaluation or reintroduce a known incompatibility. Revisit the rejection if licensing, upstream support or project requirements materially change.

## Key takeaways

Choose components by evidence and boundary fit, not by name recognition. Preserve a reference engine and a stable adapter contract. Validate mappings with known cases and keep raw outputs for diagnosis. Process and ML models have different strengths and failure modes; hybridization adds another error source. Licenses and operational dependencies matter at architecture time. A tool can be implemented and tested while remaining scientifically unvalidated for the intended farm population.

- Farm records, ML forecasts, process simulation and twin platforms solve different problems.
- Use each external system behind a versioned, licensed adapter.
- A process-model output is not interchangeable with another model's output.
- Pure ML needs representative independent outcomes and deployment-time features.
- Choose the simplest system that changes a measurable decision.
- Preserve data exportability, authority, provenance and fallback behavior.

<!-- section note -->

The final choice should state a fallback, an owner and a review date. If a component is temporarily unavailable, make that status visible in the product and logs. A stable interface makes future replacement possible but does not guarantee equivalent outputs.

## Study questions

Select a crop engine or data package and define what would make it acceptable for this project. Which units and inputs require translation? Which golden case can exercise the adapter? What license and runtime constraints apply? What independent evidence would support use for the target crop and region? Identify at least one condition under which the system should refuse a result. This transforms a software preference into a testable engineering decision that can be revisited later.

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

Product versions, licenses and upstream maintenance status can change. Verify those details from authoritative project and license sources at the time of adoption. The chapter describes general system classes and project boundary principles; it does not assert a current comparative benchmark of every agricultural software platform.

This comparison is architectural and does not claim a current product feature survey. External crop-model source code is not included in the repository. Check current licences and versions before procurement or integration.

<!-- section note -->

This chapter intentionally avoids claiming a complete ranking of named products. Such a ranking would require a current, scope-matched review and reproducible tests. The primary technical reference and project fidelity matrix should govern any specific adoption decision.

<!-- section note -->

This chapter intentionally avoids claiming a complete ranking of named products. Such a ranking would require a current, scope-matched review and reproducible tests. The primary technical reference and project fidelity matrix should govern any specific adoption decision.
