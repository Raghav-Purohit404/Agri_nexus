# 04 — One crop day, one ordered state transition

## What you will learn

This chapter follows the current crop engine through its daily transition and connects source code to the reference model contract. You will understand why ordering is part of the equation, how the crop orchestration calls a layered soil-water model, where irrigation policy enters, how stress affects the next processes, and what is written to the daily result. We will examine the reference engine and the native implementation as separate implementations with separate evidence. The native engine's mismatch is kept explicit: the wheat fixture tests remain strict expected failures, while AquaCrop-OSPy 3.1.2 is the default reference adapter. You will learn a systematic first-divergence diagnosis instead of changing tolerances or goldens. By the end, you should be able to explain how a daily row becomes a season result, identify which outputs have fixture coverage, and name the missing observations needed to validate an agronomic prediction.

The main practical skill is to distinguish a test failure from its downstream symptoms. A model report should provide enough intermediate output to narrow the cause without pretending every internal field has a validated target. You will learn to preserve the exact test contract while pursuing a concrete, falsifiable diagnosis.

## Prerequisites

Read Chapters 2 and 3. You should understand a state transition, the crop state variables introduced in the primer, and the difference between forcing, parameters, and management actions. It will help to have the current `RESULT_W2A.md` open next to the source and tests. The native source contains comments and implementation choices that are useful to inspect, but it is not the default simply because the repository contains it. A reference adapter may depend on a third-party engine, and version pinning and licensing matter. This chapter explains the interfaces and evidence that are present; it does not provide a complete independent derivation of AquaCrop internals.

The method is useful even if you have never run AquaCrop: the idea of comparing a known reference and finding the earliest divergent state applies to soil-water solvers, radiation models, and financial cashflows too. Keep the report's date attached to each measured value because later changes can supersede an old execution without rewriting the historical evidence.

## Labs in this chapter

There is no catalogue lab assigned. Perform a diagnosis trace using the first failed daily variable: record the reference and native canopy cover at DAP 112, then list every earlier value that can influence canopy at that point—GDD, adjusted time, stage, previous cover, stress coefficient, and crop parameters. Use the tests and result report to keep the tolerance unchanged. Next follow one rainfed day through the crop engine and the water-balance function, writing the input and output for each step. Mark which quantities are directly tested against the reference, which are only logged, and which have no golden series. This exercise prepares the first-divergence method used throughout the science chapters. Do not infer or fill in missing AquaCrop stress, biomass, or HI goldens; the result report explicitly states that those reference series are unavailable.

Use a new scratch file for the table and preserve the repository state. A red test can be informative if its expected failure is strict and its reason names the mismatch. Do not change the test outcome merely to make the command exit successfully; report PASS, XFAIL, or failure exactly as the test runner does. This practice is especially important when model behavior is under review.

## Chapter in brief

The crop engine is an orchestrator around daily inputs, crop-state updates, a water-balance step, stress and growth functions, and season aggregation. Its 16-step specification fixes the causal order. The reference adapter is the stable default and its pinned Tunis wheat fixture passes for yields, irrigation, and daily canopy under listed tolerances. The native implementation is experimental and its three strict expected failures record gaps in rainfed yield, irrigation, and daily canopy. The report identifies a daily canopy tolerance divergence at DAP 112 and larger seasonal discrepancies; it does not provide every internal reference variable needed to isolate the root cause. A scientifically defensible next step is targeted diagnostic instrumentation and controlled comparisons, not fabricated goldens or looser assertions. Simulator agreement remains distinct from field validation.

The chapter's central distinction is between using an engine as a reference and having evidence that it is locally accurate. The reference adapter currently supplies a reproducible simulator baseline. The experimental native engine remains a useful place to learn, instrument, and eventually improve, but its mismatches are part of the edition's visible status.

## The transition contract

Write a daily model as $S_{d+1}=F(S_d, W_d, A_d, \theta)$, where $S_d$ is the state at the start of day $d$, $W_d$ is that day's weather, $A_d$ is an intervention or management policy, and $\theta$ is the versioned parameter set. The output should include both the updated state and fluxes. Fluxes explain how a transition occurred: rainfall infiltration, runoff, drainage, irrigation, evaporation, and transpiration. A mass-balance check compares the change in stored water with inflows and outflows. If the check fails, the model should raise a named error rather than silently adjust a value to close the ledger.

The current native implementation places crop-specific decisions around a `LayeredWaterBalance` step. It computes date-relative crop time, GDD, stage, root depth, root-zone depletion, stress, canopy, potential transpiration, and irrigation policy before constructing the day's water forcing. The soil model then updates layers and returns fluxes. Actual transpiration and those fluxes feed biomass, HI, and yield updates. This division is useful: the soil module owns soil-water physics, while the crop module owns crop schedule and response. The modules share explicit values instead of reaching into each other's hidden state.

The process order is scientifically meaningful. If irrigation is decided using the beginning-of-day depletion, the model must not first add rain from later in the same transition unless the policy specifies that ordering. If root depth changes before the root-zone calculation, that day's extraction profile changes. Canopy affects soil evaporation and crop transpiration; stress may affect canopy expansion. An undocumented reordering can alter the trajectory even if no equation changes.

## A reference-oriented daily sequence

The specification enumerates the daily sequence. First, identify whether the crop is active and compute its date after planting. Then calculate thermal time and adjusted crop time, update stage and root depth, and evaluate beginning-of-day depletion. The irrigation policy uses that state and the selected schedule or threshold. The water-balance update accounts for rain and irrigation and returns runoff, evaporation, drainage, and transpiration. Crop stresses and canopy response are applied in the specified order; biomass and harvest-index formation use actual fluxes, not potential demand. The result row then records state and fluxes, checks balances, and handles maturity or crop death.

The exact reference model has more internal detail than this summary. The summary is a map for reading the code; for numerical work, follow the pinned engine and relevant authoritative model documentation. Never “simplify” an adapter's time convention without a test. The daily weather table may include days before planting, and those days can matter if fallow soil water is simulated. Crop-active time, fallow time, planting windows, and maturity boundaries must be explicit.

Here is the current native orchestration excerpt; the build extracts its exact lines and hash:

```python path=farm_twin/models/crop/aquacrop_native.py lines=154-166
# source listing generated from repository lines
```

The crop-active branch advances GDD and chooses calendar days or cumulative GDD. It computes stage and potential/actual root depth, then estimates root-zone depletion and water-stress coefficients. These are not independent helper calls: their order establishes which profile and time value are used for later growth.

A corresponding water forcing structure contains daily rain, reference ET, gross irrigation and application efficiency, crop transpiration demand, canopy cover, runoff curve number, and a season-entry flag. The water balance returns the physical fluxes used downstream. The result schema should retain potential and actual values separately to support diagnosis. A demand number is not a measurement of crop water use.

## Irrigation policy is not crop physics

Rainfed, fixed-schedule, and soil-moisture-threshold irrigation policies are different management scenarios. They affect the applied water and therefore the later state; they do not change the identity of the soil-water equation. A threshold policy typically compares root-zone depletion with a fraction of total available water and then computes gross application from net deficit and application efficiency. A seasonal cap and daily maximum can constrain that application. All such policy assumptions need explicit configuration and provenance.

This distinction matters in an experiment. Comparing an irrigated crop simulation with a rainfed one changes management, not only weather. Comparing two crops under the same policy can still imply different root profiles and stress thresholds. A good scenario manifest pins crop, initial soil water, soil layers, weather hash, planting date, irrigation strategy, crop parameter version, engine name, and seed. Otherwise, a changed output cannot be attributed to a specific intervention.

For example, a threshold can be crossed one day earlier because of an earlier canopy error; the irrigation total then changes, followed by soil water and transpiration. A one-day policy difference can propagate. The comparison therefore needs both the policy definition and the state at each decision day, not just a seasonal sum. A policy's efficiency and cap are configuration assumptions that must be versioned.

## From water flux to harvest output

Actual transpiration and ET0 feed biomass accumulation under the selected water productivity and stress rules. The model accumulates biomass through the season and updates HI during yield formation. Final yield is derived from the terminal biomass and adjusted HI plus any product-moisture conversion. Separate diagnostic columns help distinguish an error in the water balance from an error in crop conversion. Seasonal irrigation totals must use a clearly stated convention: net infiltrated irrigation and gross applied irrigation are not the same quantity. The golden fixture's seasonal irrigation target should be compared to the same reference output field, not a locally redefined total.

Yield is an endpoint. A failure of the seasonal yield test alone does not identify whether weather parsing, stage timing, transpiration, water productivity, stress, or HI caused the problem. Daily comparisons narrow the search. In this project, canopy cover and soil evaporation have reference comparisons, while the report says there are no golden reference series for stress coefficients, biomass, or HI. The adapter exposes those quantities, but exposure is not reference validation. Any new internal-variable golden needs a real source artifact, reproducible method, and provenance; do not back-calculate one from the final yield.

## First-divergence diagnosis

A reliable diagnosis proceeds in temporal order. First verify inputs: weather dates and units, ET0, planting day, initial soil profile, crop-file sentinel handling, CO2 series, and model version. Then compare daily output in ascending date and variable order, beginning with the earliest state that differs beyond its tolerance. If DAP alignment is wrong, later canopy and yield differences are expected consequences, not independent root causes. If dates align, compare GDD and adjusted time, then stage, root depth, water storage and depletion, stress coefficients, canopy, evaporation, transpiration, biomass, HI, and yield. At each step, find the first dependency that diverges and write a focused test for it.

The current report states that the native canopy trajectory matches the fixture at DAP 13 (0.0675) after calendar alignment, then first exceeds canopy tolerance at DAP 112 (native 0.93333 versus reference 0.92328). It also records seasonal rainfed yield 11.274 versus 8.931 t/ha in its current forced comparison and SMT70 irrigation 86.153 versus 36.01 mm. These are the measured reference and native result values in the dated report, not fresh runs performed for this chapter. The reference fixture and its tolerances remain unchanged. There is not enough reference output to assert that DAP 112 canopy is the cause of the seasonal irrigation or yield discrepancy; those errors require their own variable-by-variable diagnosis.

A diagnosis log should record attempt, hypothesis, exact test command, input hash, code hash, first divergent variable/day, result, and next hypothesis. After an unsuccessful attempt, reject the hypothesis with evidence and select a different one. Do not count arbitrary edits as diagnosis attempts. The project log can identify unresolved divergence without claiming that it has been repaired.

## Alternatives and trade-offs

| Architecture | Benefit | Cost | Evidence needed |
|---|---|---|---|
| Native process implementation | Full control over code, instrumentation, and Python interfaces | High verification burden and divergence risk | Reference goldens, equation-level tests, independent field data |
| Pinned external reference adapter | Reuses a known simulator and can match its fixtures | Dependency lifecycle, version pinning, adapter translation | Versioned fixture tests and documented licence |
| Seasonal statistical model | Lower computational and input burden | Less mechanistic transfer to new conditions | Season-blocked held-out local outcomes |
| Hybrid process plus residual model | Can correct systematic errors while preserving a process baseline | Requires substantial independent outcomes and strict promotion gates | Several hundred pooled plot-seasons and superiority to best simpler model |

The project uses the pinned external reference as the default engine and keeps the native engine behind explicit experimental selection with a must-show warning. That selection is a risk control. It does not make the external model field validated. A residual model must not be used to cover a known process mismatch unless it passes the project's separate data and promotion requirements.

## Novelty, limitations, and implementation evidence

The useful engineering feature is a readable Python adapter boundary and daily outputs that can be inspected, hashed, and compared. Reproducible simulator fixtures make regressions visible. The engine also exposes a clear path for future parameter draws, scenario ensembles, and state coupling. Those are implementation qualities, not proof of crop prediction skill.

Native-reference mismatch remains unresolved. Strict xfails are a truthful status marker; do not remove them or change tolerances just to obtain a green suite. The external reference adapter passes the committed simulator fixture for its stated case. It has not been shown to predict local Indian harvests, other crops, or internal variables without golden coverage. Inputs also constrain use: measured hydraulic properties, local crop parameters, real management histories, and independent outcome data are not available for the pilot. Keep these gaps in product output and technical reports.

The next research step is not to collect more numbers indiscriminately. It is to identify which measurements and controlled runs distinguish competing explanations for the mismatch. A focused diagnosis can reduce uncertainty about code behavior; independent field outcomes are still needed to estimate predictive performance. These evidence goals should be tracked as separate tasks.

## Build-yourself exercise

Write a diagnostic table with one row per stage in the daily process. For each row, name its inputs, output variable, next consumer, unit, and available test. Start from the DAP 112 canopy discrepancy and identify at least three upstream variables to inspect in order. Use source code and `RESULT_W2A.md`; do not invent reference values. Then run the existing reference-engine test and the native strict-xfail test in your Python 3.11 environment. Record exact pass/xfail counts and the command. Do not modify tolerances or fixture files. The exercise is complete when a reviewer can follow your proposed first-divergence path and see which result would confirm or reject each hypothesis.

The table can live in `docs/` as a short diagnosis note once reviewed. Include a warning that unavailable reference variables are not measured. The point is not to assert that one particular hypothesis is correct; it is to write a sequence of checks that could rule hypotheses out without contaminating the fixture. If the first divergence moves after a code change, record the new result as a new dated run.

## Common mistakes

- Treating daily operation order as an implementation detail with no physical meaning.
- Mixing gross applied irrigation with net water entering the soil.
- Comparing two simulations without pinning their initial state, weather, management, and engine versions.
- Diagnosing seasonal yield before checking the earliest daily mismatch.
- Inventing missing internal-variable goldens from a final seasonal summary.
- Treating a strict xfail as an acceptable permanent model result rather than a visible open issue.
- Calling reference-engine fixture agreement field validation.
- Assuming an adapter exposes a quantity that it has also validated.

A useful review question is: “What single observation or intermediate output would make this explanation false?” If the answer is unclear, the diagnosis is not testable yet. Keep alternative hypotheses in the issue log and avoid changing multiple processes in one patch, because a matching endpoint after several simultaneous edits is difficult to interpret. Another mistake is to compare an irrigated total that includes gross application against a reference net total; inspect the output field definition before calculating the error. Similarly, rounding root depth or dates differently can shift a threshold event. Record those conventions before interpreting any residual difference.

## Key takeaways

- The daily engine composes crop development and water balance as an ordered state transition.
- State, forcing, management, and crop parameters must remain separately versioned.
- Irrigation policy changes the simulated management scenario and needs explicit assumptions.
- Potential demand and actual fluxes must not be conflated in diagnostics or totals.
- First-divergence analysis starts with input identity and proceeds chronologically across variables.
- DAP 112 is the first recorded canopy tolerance failure; it is not proven to explain the larger seasonal errors.
- Reference-engine simulator conformance and field validation are different evidence claims.
- The native implementation remains experimental; reference AquaCrop-OSPy is the default.

When presenting this comparison, label the reference version, native flag, test status, input fixture, and date of the saved result. If any one changes, the statement may refer to a different experiment. This small reporting discipline prevents old mismatches from being repeated as current live measurements and prevents a simulator fixture from being mistaken for a field dataset.

## Study questions

1. Write the daily state-transition equation and define each term.
2. Why can changing the order of root growth, water-balance, and canopy updates change a simulation?
3. What is the difference between gross irrigation and net irrigation in a daily water balance?
4. Which diagnostic variables should be inspected before seasonal yield when a model diverges?
5. What does the DAP 112 canopy result establish, and what does it not establish?
6. Why should biomass or HI goldens not be inferred from a known final yield?
7. How do the reference adapter and native implementation differ in status?
8. Name the minimum input metadata needed to reproduce an irrigation scenario.

Answers are in Appendix E1. Chapter 5 turns from crop dynamics to provenance, data-quality checks, and the evidence record around each model input.

## Source notes

The specified 16-step daily order is in the module docstring of `farm_twin/models/crop/aquacrop_native.py`. The implementation and adapter are in `farm_twin/models/crop/`; the layered soil-water contract is under `farm_twin/models/soil/water_balance.py`. Reference fixture outcomes, tolerances, and the exact first divergence are from `RESULT_W2A.md` dated 2026-11-30. Test behavior is in `tests/test_tunis_wheat_golden.py`, `tests/test_aquacrop_reference_engine.py`, and `tests/test_crop_engine_selection.py`. The values quoted above are copied from that execution record and have not been rerun for the book build. The crop-model specification in the Master Technical Reference and V2 prompt series remains the authority for exact equations and boundary conditions.

The result report is a historical execution artifact; this chapter does not rerun the AquaCrop comparison while rendering the book. The tested default and strict xfail states were checked in the repository sources when drafting. A future change should update the result file and chapter claim together, while retaining dated evidence needed to explain the evolution of the engine.

## Further reading

Read `RESULT_W2A.md` from top to bottom before attempting native divergence repair. Open the source around the relevant daily update, then compare its adapter output with the committed reference fixture and test. Review `docs/UPDATE_LOG.md` for the engine-selection decision and `FINAL_REPORT.md` for the currently supported default. For a planned discrepancy experiment, use a new named artifact with input and code hashes; do not overwrite the old result. Chapter 5 explains why provenance and data-quality metadata are part of a scientifically meaningful simulation output.

The relevant tests should be run in an environment with the optional reference dependency available. If that dependency is missing, record the exact command as not run rather than substituting a different simulator. Chapter 16 will return to this distinction and discuss how test status, benchmark evidence, and scientific validation belong in separate report columns. A reader can also inspect the exact source hash in each printed listing and compare it with the current file. That check is valuable when reproducing a historical divergence, because a source edit after the report date may already have changed the behavior under discussion.
