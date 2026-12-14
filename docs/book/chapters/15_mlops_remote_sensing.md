# 15 — Model operations, field imaging, and pilot evidence

## What you will learn

The purpose of an operational lifecycle is to make change reviewable. A data refresh can change a feature distribution, an image processor can alter reflectance, and a new crop library can change simulator labels. Versioning these sources lets a reviewer attribute a performance change to a concrete modification instead of assuming that a model name captures the full experiment.


This chapter follows a model from data intake to a monitored pilot. You will define a reproducible dataset manifest, preserve feature timing, version a model with its training data and parameters, block image validation by field and date, and monitor drift without promoting a model automatically. The remote-sensing section explains a defensible UAV multispectral workflow: mission planning, radiometric calibration, reflectance processing, georeferencing, orthomosaic quality, plot aggregation, uncertainty, and ground observations. It distinguishes RGB canopy indicators from multispectral products and from validated crop outcomes. We also describe a staged pilot in which safety, consent, and measurement quality precede decision claims. The central rule is that imagery, models, and field observations have separate provenance; a dashboard cannot turn an experimental feature into a validated recommendation. No UAV response or farm observation is fabricated in this chapter.

## Prerequisites

A data catalog should record both technical and governance metadata. Who may use a source, for what purpose, and for how long are as important as its column names. Before a UAV survey, agree on property consent, image handling, identifiable structures, bystander privacy, flight authorization, storage location, and deletion obligations. Keep access restricted to the intended project team.


Chapters 5 and 10 cover provenance and blocked evaluation. A machine-learning feature table should be reproducible from source files, preprocessing code, labels, and split assignments. Every image observation needs acquisition time, sensor, modality, processing level, georeferencing information, plot linkage, and quality flags. A model artifact needs code commit, dependency versions, feature schema, target definition, training manifest hash, random seeds, and evaluation folds.

The pilot plots are small, so spatial support is a first-class concern. A UAV can collect fine-resolution imagery, but its pixel scale does not eliminate calibration error, misregistration, mixed boundaries, or weak labels. A measured spectral signal is not equivalent to a measured yield, nutrient deficiency, or crop stress cause.

## Chapter in brief

A model card or registry entry summarizes what a model does and does not support. Include intended use, excluded use, training population, target, evaluation design, limitations, warnings, input requirements, and rollback artifact. If those fields are unknown, state that explicitly. A model registry should not imply field validation through a green production badge when the only evidence is a simulator fixture.


MLOps for a scientific twin is reproducibility and controlled change, not simply automated deployment. Immutable dataset manifests, field/date-blocked evaluation, model registries, explicit status levels, and monitoring prevent a candidate from silently replacing a known model. UAV multispectral processing requires calibrated reflectance, accurate geometry, documented sensor and illumination conditions, and plot-level uncertainty. RGB canopy estimates and satellite pixels remain distinct evidence types. Pilot claims should progress from workflow feasibility to data quality, retrospective performance, prospective evaluation, and only then impact analysis. Drift alerts create a review task; they do not automatically recalibrate or promote parameters. Consent, privacy, and safe human oversight apply throughout.

## Data and model lifecycle

A dataset manifest records each source object’s stable identifier or hash, capture or import time, owner/consent scope, processing version, coordinate reference system, units, missingness, and label lineage. A derived feature retains a pointer to its source and transformation. If an orthomosaic is regenerated with a new radiometric panel correction or ground-control solution, it is a new artifact. Keep the prior output for reproducibility, subject to data-retention rules; do not edit a manifest in place after a model is trained.

Labels need their own provenance. A plant count may come from a manual transect, a field app, or a human-reviewed image. A yield label needs harvested mass, sampled area, moisture basis, and date. A weak or inferred label should not be stored in the same field as a direct measurement. Disagreement between labelers is evidence about label uncertainty and can be retained rather than collapsed prematurely.

Feature pipelines fit transformations only on the training partition. For images, hold out fields and dates together when that is the deployment question. The project split function drops records that overlap only one held-out axis, preventing ambiguous leakage. This is stricter than a random image split, where adjacent UAV frames from the same flight or neighboring fields can appear in train and test.

```python path=farm_twin/ml/splits.py lines=10-34
# blocked image split keeps date and field groups intact
```

A model registry should distinguish coded, tested, integrated, and validated statuses. Promotion includes the training-data hash, model artifact hash, target environment, safety thresholds, monitoring plan, rollback version, and a human approver. A new model can run in shadow mode and compare predictions without controlling recommendations. Rollback should restore the earlier artifact and configuration, not merely change a visible label.

## Monitoring and drift

Monitor input quality, missingness, range violations, feature distribution, prediction distribution, calibration error when labels arrive, and operational outcomes. Separate covariate drift from concept drift: the feature distribution can change while the relationship remains stable, or the relationship can change even if summary distributions look similar. A drift metric is a signal to investigate, not a diagnosis. Seasonal weather shifts, new varieties, camera changes, sensor firmware, and management practice can all change the data-generating process.

Outcome monitoring has delay. Yield labels may arrive months after a recommendation. Preserve prediction-time features and the original prediction so later outcomes can be evaluated fairly. Do not backfill revised weather or corrected soil values into the historical prediction input without a versioned correction record. Calibration candidates remain candidates until an explicit promotion gate and validation review pass.

For small sample sizes, drift tests can be noisy. Report the sample window, reference dataset, uncertainty, and minimum support. A large score shift can result from a few unusual plots; an average score can conceal severe subgroup failures. Keep field, crop, season, sensor, and provenance strata available for review while protecting personally identifying details.

## UAV multispectral workflow

A defensible UAV workflow begins with a question and a sampling plan. Choose sensor bands and spatial resolution for a measurable target, not because “multispectral” sounds more scientific. Record aircraft, camera, lens, firmware, flight altitude, speed, overlap, exposure, shutter, gain, time, cloud and illumination conditions, wind, and operator. Follow aviation rules and property consent requirements. Preflight check the sensor, calibration panel, storage, and ground-control layout.

Radiometric calibration converts digital numbers to a reflectance estimate using appropriate sensor calibration and reference observations. Capture calibration-panel images under the same illumination conditions prescribed by the sensor workflow. If illumination changes materially, panel correction alone may not remove the effect. Record panel identity, certified or stated reflectance, image timing, and processing software version. Avoid claiming absolute reflectance if the instrument workflow only supports relative indices.

Photogrammetric processing aligns overlapping images, estimates camera poses, constructs a point cloud, and creates an orthomosaic or surface model. Ground control or RTK/PPK georeferencing should be evaluated with independent check points, not only the points used to fit the mosaic. Report horizontal and vertical residuals, missing areas, seam artifacts, and image sharpness. The mapping error should be compared with plot dimensions. If boundary uncertainty is comparable to plot width, plot-level aggregation is unstable.

At plot extraction, retain the polygon version and CRS, boundary buffer rule, pixel count, masked area, nodata fraction, and aggregation statistic. A mean spectral index may be dominated by soil or neighboring vegetation. An interior buffer can reduce edge mixing but may remove most pixels from a tiny plot. Report how many valid pixels remain and carry spatial sampling uncertainty. Do not manufacture sub-pixel detail by resampling a coarse image to a finer grid; interpolation creates display pixels, not new observations.

Indices such as NDVI or red-edge ratios are transformations of reflectance bands. Their relationship to canopy cover, biomass, water stress, or yield depends on crop, stage, canopy closure, illumination, sensor response, and calibration. Saturation can reduce sensitivity at high biomass; bare soil can dominate early-season signals. Train and validate against independent field measurements with season/field blocking. A feature importance score does not establish causality or diagnose a deficiency.

## RGB canopy and multispectral distinctions

The current RGB canopy routine estimates green fraction by channel ordering and returns uncertainty metadata and a must-show warning. It is an unvalidated image heuristic. It cannot separate green crop from green weeds, recover canopy height, or quantify chlorophyll. A photograph captured under different white balance or shadows can change the fraction without a biological change. Treat the output as an estimated image feature with its method and warning, not as a measured canopy variable.

Multispectral sensors add band-specific measurements but also require band alignment, calibration, and sensor characterization. Red-edge or NIR signals can improve sensitivity for some targets, but a larger number of bands does not guarantee more information. For agronomic interpretation, use synchronized ground references such as leaf area, biomass, soil moisture, or visual disease labels. Record measurement method and uncertainty, and avoid training a model on labels that were themselves inferred from the same image features.

Satellite products have different spatial and temporal support from UAV imagery. A Sentinel-2 pixel may cover 100 m² nominally, larger than each pilot plot. A UAV mosaic cannot simply be treated as ground truth for the satellite pixel without co-registration, scale matching, and an aggregation design. For plot analysis, document the point-spread and geolocation uncertainty and label mixed-pixel values as contextual rather than precise plot measurements.

## Pilot design and evidence milestones

A pilot should have an explicit objective, population, workflow, measures, failure criteria, consent, data-retention plan, and responsible agronomist. Start with workflow feasibility: can the system ingest a real soil report, validate a plot, run a supported model, and display provenance? Next assess data quality and repeatability. Then evaluate historical predictions with held-out seasons and fields. Prospective shadow mode records predictions before outcomes without influencing actions. Only after safe performance and governance review should decision support affect interventions.

A useful pilot records time-stamped recommendations, approvals, actual interventions, deviations, and subsequent observations. If the system is not randomized, an observed outcome after a recommendation does not prove that the recommendation caused the outcome. Farmers may choose actions based on unrecorded knowledge, weather, or credit. A causal impact study needs an appropriate design, comparison, and ethical review. Product adoption and user satisfaction are different measures from agronomic impact.

Remote-sensing data collection should use consistent flight protocols across dates and plots. Include ground control, calibration panels, field notes, and replicate plots or transects where feasible. If data are sparse, describe the case study and avoid broad generalization. A small pilot can validate workflow and identify failure modes without validating a crop-response model.

## Alternatives and trade-offs

Sensor selection should account for total lifecycle cost: aircraft and payload, calibration equipment, trained operators, processing time, storage, permissions, and repeat flights. A lower-cost RGB system can answer a coarse canopy-development question while a complex multispectral workflow may be unjustified. Match the instrument to a prespecified variable and attainable validation, not to a desire for more bands.


| Observation path | Strength | Limitation |
|---|---|---|
| Manual field protocol | Direct link to a defined trait | Labor, observer variability, limited coverage |
| RGB UAV | Low-cost high-resolution imagery | Illumination and color ambiguity |
| Multispectral UAV | Band-specific canopy signals | Calibration, cost, geometry and interpretation burden |
| Sentinel-2 | Repeated regional coverage | Mixed pixels for small pilot plots |
| IoT sensor | High-frequency local series | Placement, calibration, maintenance and representativeness |

Choose the least complex observation source that measures the target at adequate spatial and temporal support. Combining sensors may help if their uncertainties and observation operators are explicit. More data streams can also multiply missingness, calibration effort, privacy risk, and failure points.

## Limitations and unresolved questions

UAV data are sensitive geospatial records. Image frames may reveal homes, people, equipment, or neighboring property even when the target is vegetation. Minimize collection, blur or remove irrelevant identifiable content where appropriate, constrain sharing, and document consent. A map layer without explicit ownership and purpose can create privacy and trust harms beyond the scientific error of a poor model.


No UAV dataset is included in this chapter, and no flight or model validation result is claimed. Camera specifications, calibration standards, flight permission, weather, and survey-control quality are deployment-specific. The current RGB green-fraction output is marked unvalidated; agrivoltaic response and sub-pixel remote-sensing inference remain experimental. The project’s tiny plot geometry makes boundary and pixel support consequential.

Machine-learning performance can be optimistic if images from the same flight, field, date, or harvest crew leak across partitions. Even blocked metrics can be uncertain when only a few independent seasons or farms exist. A high-resolution image may have thousands of pixels but only one independent plot outcome; pixel count is not sample size. Report independent fields and seasons, not raw pixel totals, when describing evidence strength.

## Build-yourself exercise

Specify a shadow deployment that produces predictions but cannot modify the active farm plan. Define the comparison window, logging schema, alert threshold, responsible reviewer, and rollback. Test a sensor firmware change, missing-band image, and out-of-range feature. The system should mark the input unsupported or route it to a validated alternative instead of presenting a silent estimate.


For a hypothetical UAV flight, write a data manifest with sensor, band names, calibration-panel observations, flight parameters, CRS, ground-control/check-point residuals, processing hash, plot boundary version, valid pixel count, and provenance. Define an independent test split by held-out date and field. Specify what field measurement would be used to validate a canopy feature and which model status remains until that evidence exists.

For a pilot, freeze the objective and success/failure criteria before recruitment. Separate workflow metrics, model metrics, user outcomes, and causal impact. Include consent and deletion procedures. Trace one recommendation to the exact model and data artifact that produced it, then show how a later measured outcome is appended without modifying that prediction. This is a design exercise; do not invent flight data or farm results.

## Common mistakes

- Treating pixels as independent labeled samples when they share one plot outcome.
- Randomly splitting neighboring frames from the same flight into train and test.
- Confusing resampled display resolution with true sensor resolution.
- Calling digital number values calibrated reflectance.
- Reporting plot means without valid pixel counts and boundary uncertainty.
- Treating RGB green fraction as measured crop cover or a diagnosed stress.
- Using the same imagery to define features and create unreviewed target labels.
- Inferring causation from a farmer’s nonrandom action and subsequent yield.
- Promoting a model automatically from a drift alert.
- Claiming UAV or field validation without a real dataset and evidence link.

A particularly subtle failure is using orthomosaic alignment points as the only accuracy report. Fit residuals can be low even when the surface is warped between controls. Independent check points reveal generalization of the georeferencing solution. Also report the scale of residual error relative to the small plot, since a fixed 20 cm error has different consequences for a broad field and a 55.74 m² plot.

## Key takeaways

Release gates should be proportional to consequence. A visualization-only canopy index can be labeled experimental and evaluated safely; an irrigation action requires stronger evidence, feasibility checks, and explicit approval. Record which product paths consume each model version so a rollback or warning reaches every interface and agent that could surface its output.


- Treat datasets, labels, model artifacts, and predictions as versioned evidence with provenance.
- Hold out independent dates and fields for image validation; pixels are not independent field outcomes.
- UAV multispectral analysis requires calibration, georeferencing checks, quality flags, and uncertainty.
- A spectral index is not a direct measurement of crop health or yield.
- Pilot plots are smaller than a nominal Sentinel-2 pixel; satellite signals are mixed-pixel context.
- Drift creates an investigation trigger, never automatic calibration promotion.
- Separate workflow feasibility, model performance, prospective evaluation, and causal impact claims.

The value of remote sensing lies in a well-designed measurement chain tied to a decision. When that chain is incomplete, preserve an experimental status and show the warning. A transparent gap is better than a precise-looking value unsupported by calibration or field evidence.

## Study questions

1. What belongs in a reproducible image dataset manifest?
2. Why are pixels from one plot not independent validation samples?
3. What is the difference between digital numbers and reflectance?
4. Why do independent check points matter in UAV photogrammetry?
5. What are the main limitations of RGB green-fraction estimation?
6. Why is Sentinel-2 sub-pixel support important for the pilot geometry?
7. How should plot aggregation report edge mixing and valid pixel counts?
8. What evidence separates a workflow pilot from field validation?
9. Why does a drift alert not justify automatic model promotion?
10. What design is needed for causal impact claims?

Answers appear in Appendix E1. Chapter 16 consolidates tests, release evidence, and reproducible verification.

## Source notes

The chapter’s code example demonstrates grouping logic, not an end-to-end UAV workflow. It requires date and field metadata and intentionally excludes ambiguous overlap groups. Confirm its behavior with tests and the current ML evaluation configuration before using it as the only protection against leakage. Training labels and field mappings still require independent review.


Image split code is `farm_twin/ml/splits.py`; RGB canopy estimation is `farm_twin/ml/canopy.py`; image protocol and metric modules are adjacent in `farm_twin/ml/`. Pilot plot areas and the sub-pixel fact come from `docs/spec_digest.md`. This chapter does not report a real UAV flight, sensor calibration, image dataset, or agronomic validation result.

The UAV workflow is a measurement and quality-control description. Specific sensor calibration procedures depend on instrument documentation and should be followed exactly. Do not infer a camera’s spectral response or absolute reflectance accuracy from its band labels. The implementation status and test index determine whether a given image adapter is coded, tested, integrated, or validated.

## Further reading

For reproducibility, examine open geospatial metadata standards and the data-provider product specifications for each image. Record the processing level and reflectance scaling rather than relying on a filename. Compare the orthomosaic’s checkpoint residuals with plot width and intended analytical scale. A technically valid map can still be unsuitable for plot-level inference if its positional error is large relative to the target.


Consult the camera manufacturer’s radiometric and geometric calibration guidance, photogrammetry documentation for independent checkpoint design, and remote-sensing literature on mixed pixels and scale mismatch. Review the data governance plan before collecting identifiable imagery or georeferenced farm information. For ML validation, inspect the repository’s blocked field/date split implementation and current tests.

Before a field campaign, pilot the complete processing chain on a small calibration dataset and save all intermediate quality reports. Verify that the returned CRS, reflectance scale, nodata mask, plot pixel count, and timestamp survive ingestion. Have an agronomist define an independent field measurement that is relevant to the intended claim. Do not use the same plot-season labels to fit, tune, and validate an imaging model.
