# 03 — Crop growth as linked processes

## What you will learn

This chapter gives the conceptual and mathematical vocabulary needed to read a daily crop simulation. It separates phenology (the crop's timing), roots and access to soil water, canopy growth, transpiration, biomass accumulation, stress, harvest-index formation, and final yield. You will work through growing degree days using the project's exact three methods, and see why two implementations that share the label “thermal time” can produce different stage dates. A crop model is a sequence of state updates whose outputs become later inputs; it is not a single equation converting rainfall into yield. You will learn how to inspect a crop parameter set, why missing crop-file values can mean “derive at run time,” how to interpret a supplied wheat simulator fixture, and how to avoid claiming field validity from fixture agreement. These foundations prepare you for Chapter 4, where the implementation and daily order are examined in detail.

You will also learn to separate process fidelity from parameter quality. A well-implemented equation with a borrowed parameter can still give a poor local result, while a simpler model may sometimes be the more honest baseline. Keep asking which observation could falsify the explanation and which state output would reveal an early divergence before harvest.

## Prerequisites

You should understand the units millimetres, degrees Celsius, days after planting, and tonnes per hectare. Chapter 1's distinction between measurements, assumptions, and model predictions applies throughout. For this chapter, it helps to be comfortable with a recurrence: today's state is calculated from yesterday's state and today's forcing. The equations use dimensionless fractions as well as rates, so check units at every multiplication. You do not need to memorize the AquaCrop equations. The purpose is to recognize the process chain, know which inputs control each step, and find the specification or test that defines a particular implementation. Crop-specific values should always come from a versioned, sourced configuration; examples marked illustrative are only arithmetic demonstrations.

If you are unfamiliar with the crop cycle, think of emergence as establishment, vegetative growth as leaf and stem development, flowering as reproductive transition, yield formation as harvested-organ development, and senescence as decline toward maturity. These labels have crop-specific meanings and calendar ranges; they are not universal parameter values. This chapter uses the process names to orient you before implementation details.

## Labs in this chapter

There is no catalogue coding lab in this chapter. Make a process diagram for one crop season, starting with weather and ending with dry yield. Label every arrow with a state variable or flux: thermal time, stage, root depth, soil water, stress coefficient, canopy cover, transpiration, biomass, harvest index, and yield. Then read `farm_twin/models/crop/aquacrop_native.py` and compare its daily operation order with the diagram. Mark any parameter that comes from a crop file, soil profile, weather row, or management plan. Finally, locate the golden comparison in `tests/test_tunis_wheat_golden.py` and explain what it does and does not establish. This is a useful systems lab because a wrong order can change later state even when every individual equation appears plausible.

A good diagram also records temporal alignment: does rainfall apply before or after irrigation today; is stress computed from beginning-of-day or updated water; when does a daily biomass increment enter the cumulative total? Use separate colors for state, forcing, parameters, and actions. If two arrows form a cycle, write down the explicit lag or solver rule rather than drawing an unexplained loop. Keep the artifact as a review note that another developer can reproduce.

## Chapter in brief

A crop simulation begins with crop and site configuration plus daily weather and management. It advances a calendar by days or accumulated thermal time, develops roots subject to soil constraints, updates soil water, computes stresses and canopy, estimates actual transpiration, accumulates biomass, and forms harvest index and yield. The relevant AquaCrop-style model is water driven: water productivity links biomass to transpiration, while stress and crop parameters modify the response. Season fixtures provide reproducible expected results for a specified crop, soil, climate, planting date, and simulator version. The bundled Tunis wheat reference fixture is not an Indian field validation set. In this repository the native engine diverges from the reference fixture beyond specified tolerances and its tests are strict expected failures; the reference adapter remains the default. Crop support and scientific validity must be described configuration by configuration.

The central scientific caution is that a calibrated simulator is not automatically a validated twin for a particular farm. Fixture tests protect implementation fidelity against drift; field evaluation asks whether predictions generalize to independent observed seasons and management. Those are different experiments and should be reported separately.

## Why a daily crop model is a process model

Yield is the end of a causal chain. Weather supplies temperature, rain, and atmospheric demand. Temperature advances thermal time and changes developmental stage. Root development governs the soil volume from which water can be extracted. Rain and irrigation alter soil storage, while runoff and drainage remove water from the root zone. Water stress can constrain canopy expansion, accelerate senescence, reduce transpiration, and change the harvest index. Radiation may limit productivity when an explicit light pathway is configured. Salinity or nutrient processes may also affect response when the relevant modules are coupled. Biomass and grain yield are therefore downstream summaries of many interacting states.

This explains why matching a final yield alone is weak evidence. Two models can arrive at a similar harvest number for different reasons: one may overestimate canopy but underestimate water productivity; another may get phenology right but compensate with an incorrect harvest index. Daily diagnostics such as canopy cover, root depth, stress coefficients, transpiration, and water storage help localize divergence. The golden acceptance criteria accordingly include dry yield, seasonal irrigation, and daily canopy cover for the specified reference case. They do not assert that every unobserved internal variable is correct.

The crop's “state” must be distinguished from inputs and parameters. State changes through time: accumulated thermal time, current stage, root depth, canopy cover, biomass, and harvest-index progress. Forcing changes by date: maximum and minimum temperature, precipitation, and reference evapotranspiration. Parameters describe a crop or soil: base temperature, stage lengths, canopy growth coefficient, rooting characteristics, water productivity, and harvest-index behavior. Management is an intervention: planting, irrigation, fertility application, or harvest. Keeping these categories separate makes it possible to ask whether a discrepancy came from weather, a parameter, an action, or a numerical update.

## Thermal time and the worked GDD example

Growing degree days (GDD) approximate development by summing daily temperature above a crop base temperature. A generic expression is

$$
GDD_d = \max(0, T_{\mathrm{effective},d} - T_{\mathrm{base}}), \qquad GDD_{\mathrm{cum},d}=\sum_{j=1}^{d}GDD_j.
$$

The difficult part is the definition of effective temperature. The project implements three methods. Method 1 averages the daily maximum and minimum first, then clips that mean to the crop's base and upper thresholds. Method 2 caps the maximum at the upper threshold and raises the minimum to the base threshold, then averages. Method 3 clips both maximum and minimum individually to the permitted interval before averaging. All are plausible conventions, but they are not interchangeable at threshold-crossing temperatures. The crop configuration must select the method, and the test must preserve it.

Use the hand-checked fixture case: $T_{max}=34$, $T_{min}=18$, $T_{base}=0$, and $T_{upper}=26$ °C. Method 1 first obtains the mean of 26 °C, which is already at the upper cap, so daily GDD is 26 °C-days. Methods 2 and 3 both yield $(26+18)/2=22$ °C-days. Over a run of days, that difference accumulates. A stage threshold of 1,000 GDD would therefore be reached on a different date even if every other equation were identical. This arithmetic is a reproducibility check, not a universal crop threshold.

The implementation is explicit:

```python path=farm_twin/models/crop/phenology_roots.py lines=35-46
# extracted from the project source at build time
```

The printed code listing is exact and hashed. It shows the three branch definitions and rejects an unsupported method instead of silently falling back. When diagnosing a stage mismatch, first confirm crop method, input temperatures, clipping order, units, cumulative initialization, and delayed-time convention. Only then inspect stage-length parameters.

## Stage timing and root access

The calendar can use days after planting or cumulative GDD. A crop configuration assigns durations to emergence, root development, canopy senescence, maturity, flowering, and yield formation. The adjusted clock may be delayed when stress postpones canopy development. That delay is a stateful quantity: it changes future stage timing, so it should be updated by a documented rule and included in daily diagnostics. Calendar type is a parameter, not a choice to infer from whichever result fits best.

Potential root depth grows toward a configured maximum. Actual roots can be shallower because a restrictive layer, shallow soil, or dry layer limits expansion. The specified potential-root curve has an initial depth and a maximum-depth stage; actual daily growth is further scaled by water conditions in the layer being entered. Consequently, a soil profile is not a decorative metadata field. Layer depths and hydraulic values determine which water stores are reachable. If those values are missing, a simulation must preserve uncertainty or refuse a use that requires them; it cannot quietly copy a neighboring farm's profile.

Rooting also creates an interaction between crop and soil modules. A deeper root profile changes total available water and depletion. That changes stress and actual transpiration, which changes biomass and possibly development. When the engine updates roots before the day's water extraction, that ordering has meaning. The state order and the chosen time convention should be documented so independent implementations can reproduce a season.

## Canopy, transpiration, and biomass

Canopy cover expresses the fraction of ground shaded or occupied by crop foliage. It develops from an initial value toward a maximum according to crop traits and elapsed time, with expansion and senescence stresses modifying growth. A canopy trajectory controls the fraction of soil exposed to evaporation and is an important observable for remote sensing, though a satellite-derived cover estimate has its own scale and mixed-pixel errors. A single canopy observation cannot uniquely determine biomass, water stress, or phenology; several states can produce similar cover.

Potential crop transpiration is often related to reference evapotranspiration, a crop coefficient, canopy cover, and temperature response. Actual transpiration then depends on root-zone supply and stress. In a water-driven AquaCrop formulation, biomass accumulation is connected to normalized transpiration by water productivity, with a CO2 productivity factor and other stress multipliers where configured. In schematic form, $\Delta B \propto WP \cdot (T_r/ET_0)$ after unit normalization and stress adjustment. The exact conversion factors, normalization choices, and stress rules matter; the schematic equation is not a replacement for the specified implementation.

Potential and actual fluxes must not be confused. $T_{r,pot}$ describes demand under the unstressed response, while $T_r$ is constrained by supply and stress. Their difference is informative about water limitation. If soil water is absent or estimated, uncertainty should pass through the result. Reporting a two-decimal yield without the forcing, profile, and model status can create an unjustified impression of precision.

## Harvest index and yield

Harvest index (HI) relates harvestable yield to above-ground biomass for the crop type. In this model family it develops over a yield-formation period and can be adjusted for stress during sensitive stages. It is not simply a fixed constant to multiply by seasonal biomass when the crop model includes flowering, pollination, or grain-filling stress. Crop traits control how the reference HI develops and which stress effects apply. The final dry yield is computed from biomass and adjusted HI, with configuration for the non-harvestable fraction where specified.

A teaching calculation helps interpret the relationship without claiming a crop parameter. Suppose, purely illustratively, a model produces 10 t/ha of above-ground biomass and an adjusted HI of 0.4. The simple product is 4 t/ha of harvestable yield before any configured correction. Neither 10 nor 0.4 is asserted as a Jodhpur observation or wheat parameter here. The example only shows why a 10% relative error in biomass can propagate to yield, and why an incorrect HI trajectory can create a yield error even if biomass is accurate. Actual project inputs must come from the versioned crop file and the specified equation.

## Reading the wheat golden fixture honestly

The reference fixture uses AquaCrop-OSPy 3.1.2, a SandyLoam profile, wheat planted on 15 October, initial water at field capacity, and bundled Tunis weather seasons. The digest gives six rainfed dry yields: 8.930, 8.393, 9.139, 8.776, 8.710, and 8.913 t/ha. It also gives seasonal irrigation values for a 70% soil-moisture threshold: 36.0, 85.9, 62.2, 111.0, 50.0, and 36.9 mm. The acceptance tolerances are ±3% yield, ±5 mm irrigation, and ±0.01 daily canopy cover. These are reference outputs for those exact configurations.

The native implementation's current rainfed and irrigation tests are strict xfails because measured outputs diverge from the pinned reference beyond these tolerances. The failure reasons record representative values; do not hide this by loosening tolerances or substituting a new golden. The default engine selection remains the reference implementation. This result is useful because it identifies a remaining implementation gap while leaving the fixture intact. It does not tell us which crop is better for a Rajasthan plot, nor does it validate the reference simulator against measured local harvests.

## Alternatives and trade-offs

| Approach | Strength | Limitation | Appropriate use |
|---|---|---|---|
| Seasonal yield regression | Low input burden and simple baseline | Hides daily water and phenology mechanisms | Baseline when only season summaries exist |
| Degree-day stage model plus empirical yield | Transparent timing and modest data need | Weak representation of soil-water feedback | Screening with clearly bounded claims |
| Water-driven daily crop model | Couples weather, soil storage, stress, and growth | Needs detailed parameters and validation | Process simulation with explicit uncertainty |
| Radiation-use efficiency model | Direct light and canopy link | Requires radiation and calibrated efficiency | When radiation observations and crop traits exist |
| Crop simulator adapter | Uses a maintained reference engine | Dependency/version behavior and input format require control | Reference path where the executable/library is available |

No model family is universally best. A simpler empirical model can be more defensible when local data are scarce, provided its use is limited and uncertainty is shown. A process model does not earn credibility by having more state variables; each added process creates parameter and validation demands.

## Novelty, limitations, and open scientific questions

The project emphasizes traceable crop configuration, explicit soil and weather inputs, daily coupling, and reproducible reference comparisons. Its architecture can host additional crop traits without hard-wiring all crops into one equation. The current reference fixture, however, is wheat and Tunis climate. Several regional crop profiles remain unverified analogs, which must be identified as such with a visible warning. No Indian crop parameter becomes validated just because its schema accepts a crop identifier.

The water-driven fidelity level does not automatically model pests, disease, lodging, dynamic light response, nutrient limitation, or salinity feedback. Optional modules can couple some of these effects, but their availability and evidence vary. The two strict xfails in native engine goldens are direct limitations, not cosmetic test noise. Experimentally validated crop response would require quality field measurements across seasons and management regimes, not only simulator-to-simulator agreement. Record unsupported processes and unvalidated parameter values at the point of use.

## Build-yourself exercise

Using only the supplied reference fixture, reproduce the GDD example above in a short script that calls `growing_degree_days` for methods 1, 2, and 3. Assert the expected values from the digest without changing the implementation. Then open one weather row and manually verify the clipping order. In a notebook, plot cumulative GDD for a small invented temperature series labeled as a toy example; compare when a hypothetical stage threshold is crossed under each method. Do not label the toy threshold as a crop parameter. Finally, inspect the wheat golden test and summarize its xfail reason in one sentence, including the tolerance and the reference version. The exercise checks code against a hand-computed result and teaches you to preserve a known failure instead of editing a golden to match it.

The test should be independent enough to catch an incorrect clipping order; avoid copying the function result as the expected value. Write each arithmetic step down first, then run the test and compare. If a method fails, inspect its source and make no change to expected values until you identify whether the code or hand calculation is wrong. Preserve the run output with the source commit if you use this exercise in a teaching session.

## Common mistakes

- Using one GDD method in code and another in crop parameters or documentation.
- Treating planting date and thermal time as interchangeable without checking calendar type.
- Interpreting potential root depth as actual access through a dry or restrictive soil layer.
- Equating potential transpiration with water actually extracted by the crop.
- Multiplying biomass by a fixed harvest index when the model specifies a time-varying, stress-adjusted trajectory.
- Treating a passing simulator fixture as field validation.
- Assuming a wheat fixture validates other crops or Indian parameter analogs.
- Removing an xfail or changing a tolerance before diagnosing the divergence.

A final practical mistake is to judge the simulator from a chart whose axes omit units or whose season label hides the planting date. Always include the crop configuration identifier and simulator version when showing a curve. If a visualization uses normalized units or crops the y-axis, explain that choice so the visual impression does not overstate a small difference or conceal a large one.

## Key takeaways

- Crop yield is the end of a time-ordered process chain, not a direct function of rain alone.
- Phenology, roots, canopy, soil water, transpiration, biomass, and harvest index carry distinct state and parameter meanings.
- GDD clipping methods differ at temperature thresholds; the exact method is part of model identity.
- Soil hydraulic data determine root-zone access and must not be invented when absent.
- Potential and actual fluxes answer different questions and should remain separately available.
- The bundled wheat goldens characterize simulator agreement for a specified Tunis configuration and AquaCrop-OSPy version.
- The native engine currently fails two strict reference comparisons; the reference engine remains the default.
- Unsupported processes and unverified crop configurations require an explicit visible limitation.

These distinctions make debugging efficient. When the outcome differs, locate the first day and variable where the trajectory departs, then inspect that variable's inputs and prior state. Changing harvest index to repair a water-balance divergence may make one summary match while worsening the physical model. Preserve golden values while diagnosing the chain.

## Study questions

1. Why can two crop models produce similar final yields while having different daily trajectories?
2. Calculate methods 1 and 3 GDD for the fixture values and explain why they differ.
3. What is the difference between potential and actual root depth?
4. How does canopy cover influence both soil evaporation and transpiration?
5. Why must biomass and harvest index be inspected separately when diagnosing yield error?
6. What conditions define the bundled wheat simulator fixture?
7. What does the current native-engine strict xfail tell a developer?
8. Name two claims that the wheat fixture cannot support about an Indian farm.

Answers are in Appendix E1. Chapter 4 follows a single simulation day through the engine and turns this process map into code-level reasoning.

## Source notes

Crop equations and the daily order in this chapter are grounded in `farm_twin/models/crop/` module documentation and implementations, especially `phenology_roots.py`, `canopy.py`, `stress.py`, `transpiration_biomass_hi.py`, and `aquacrop_native.py`. Golden values and tolerances are taken from `docs/spec_digest.md` and the bundled fixture under `tests/golden/`; the strict xfail reasons are in `tests/test_tunis_wheat_golden.py`. The authoritative crop-model formulation is in the Master Technical Reference crop section and the V2 crop-engine prompt. Illustrative arithmetic is explicitly labeled and is not a parameter source. If code or fixture metadata changes, rebuild the listing and revisit the acceptance discussion before reusing it.

The reference weather and crop files are research fixtures, not measurements from the pilot property. Their inclusion makes comparison reproducible, but limits external interpretation. The illustrative biomass and HI values were selected solely to make multiplication transparent and do not appear in a project parameter file. Parameter claims require their own source citation and verification state.

## Further reading

Read the crop-engine section of the Master Technical Reference alongside the module docstrings, then inspect the actual fixture JSON and daily climate data. Compare `tests/test_w2a_goldens.py` with `tests/test_tunis_wheat_golden.py`: one covers accepted reference outputs and the other documents native deviations as strict expected failures. Consult the selected AquaCrop-OSPy version's own documentation and license before using it outside the configured adapter boundary. For field validation, later chapters explain blocked evaluation and why a simulator-generated target cannot substitute for independent harvest observations.

When a reference engine is available only as an optional dependency, keep it behind an adapter and report the exact version that produced the golden. Do not replace it silently when deployment lacks the package. The native implementation and reference adapter are separate scientific implementations, each with a distinct status. This matters in Chapter 4 when the update order and first divergence are examined. For parameter interpretation, consult the crop parameter file together with its provenance and support status. For validation design, read the experiment chapter before comparing a model against observations collected after a recommendation was made.
