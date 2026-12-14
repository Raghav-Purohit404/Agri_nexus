# 08 — Data assimilation: update a state without rewriting history

## What you will learn

This chapter introduces the Ensemble Kalman Filter (EnKF) as a sequential state-estimation method. You will distinguish state assimilation from parameter calibration, derive the linear Kalman analysis update, and see how an ensemble approximates covariance when the state is too large for a hand-specified covariance matrix. You will learn what an observation operator does, why the observation covariance must match units and uncertainty, how multiplicative inflation and Gaspari–Cohn localization address ensemble limitations, and where nonlinear or non-Gaussian states cause trouble. Two coding labs implement a one-dimensional stochastic EnKF update and its localization taper with explicit random generators. The chapter also explains an important limit: the existing EnKF seam can accept an externally supplied ensemble, but that interface is not HALO inference. Observations remain append-only; assimilation creates a separate posterior state estimate and never overwrites the original measurement record.

You will learn to read the analysis step as a probabilistic correction with explicit assumptions, not a repair command that forces the model to match a sensor. A large correction may be justified when an observation is precise, but it can also reveal an error in the forecast or observation model. Diagnostics should explain which interpretation is supported.

## Prerequisites

Read Chapters 5 through 7 and be comfortable with vectors, matrices, means, covariance, and random sampling. You need to distinguish an observation from a latent state estimate and understand why their units and errors differ. The filter does not decide whether an observation is trustworthy; the ingestion and quality process must do that first. The toy lab is a linear scalar illustration, while a farm twin may have states spanning soil-water layers, canopy, biomass, and other quantities with nonlinear dynamics. Do not treat the lab's simple observation matrix as a universal farm sensor model.

The filter's output distribution depends on the ensemble supplied to it. If every member begins with the same value, the sample covariance is zero and the observation cannot update unrelated state elements through cross-correlation. A useful ensemble therefore needs a defensible spread and dependence structure, with metadata describing where that spread came from. An ensemble assembled from prior parameter draws is different from one created by perturbing a single state, and each carries different assumptions. The initialization procedure is part of the filter specification and should be reviewed alongside the update equations.

## Labs in this chapter

**Lab 8.1 — Scalar stochastic EnKF.** Implement an analysis update for a small ensemble, one linear observation operator, and an observation covariance. Supply a NumPy `Generator`, perturb observations, and verify deterministic replay for a fixed seed.

**Lab 8.2 — Localization taper.** Implement the compact Gaspari–Cohn correlation function and test its symmetry, known polynomial values, range, and support. Both labs use synthetic numbers, fail on the incomplete starter, pass with the private reference, and catch an intentionally wrong implementation. They illustrate numerical mechanics only and do not assimilate field data or modify the project filter.

Read the expected properties before implementing. The stochastic update has a random component, but its output should be exactly reproducible when the same explicit generator seed is supplied. This demonstrates controlled randomness rather than a fixed answer hidden in global state. The taper lab is deterministic and isolates the polynomial and boundary behavior from matrix calculations.

## Chapter in brief

Data assimilation uses a dynamic model to forecast a distribution over hidden state, then combines that forecast with a new observation. For a linear observation operator and approximately Gaussian errors, Kalman gain weights the innovation according to forecast and observation covariance. The EnKF estimates these covariances from a finite ensemble of model states. Inflation can counter ensemble under-dispersion; localization can reduce spurious long-distance correlations caused by small ensembles. The filter's posterior is an estimate of state at a time, not a new observation and not a fitted long-term parameter. Poor observation operators, correlated errors, an underdispersed ensemble, or violated physical constraints can make an apparently precise update wrong. The project implementation is a basic stochastic EnKF and should be treated with these limitations visible.

Assimilation is useful when new observations arrive during a season and the system needs a revised estimate of current conditions. It does not erase the previous prediction; retaining forecast and analysis states makes the update inspectable. This distinction also supports monitoring: forecast innovations can reveal systematic bias that would disappear if only the corrected posterior were stored.

## State estimation versus parameter calibration

State assimilation updates a latent state using observations arriving through time. Parameter calibration estimates persistent or slowly varying parameters from a collection of observations and compares performance across seasons. For example, a sensor can update today's root-zone moisture estimate; a multi-season calibration might estimate a soil hydraulic parameter. If a state correction is saved as a measured soil-water value, the record becomes false. The observed reading remains append-only with its provenance and uncertainty, while the assimilation result is stored as a model-derived state estimate with filter version and ensemble metadata.

The distinction also affects evaluation. A hindcast that assimilates observations from a held-out period is no longer a pure open-loop prediction for that period. It may be a valid data-assimilation experiment, but it must be evaluated as a sequential update and compared with a baseline given the same observations. Leakage occurs if future observations are used to adjust an earlier state or if the held-out season contributes to parameter fitting. Every analysis time should state which observations were available by then.

## Linear Kalman analysis

Let a forecast ensemble $X$ have $N$ members and state dimension $n_x$. Its sample mean is $\bar x$ and anomaly matrix is $A=X-\bar x$. For a linear observation operator $H$, projected observations are $HX$, with anomaly matrix $HA$. Sample cross covariance and observation-space covariance are

$$
P_{xy}=\frac{A^T(HA)}{N-1}, \qquad P_{yy}=\frac{(HA)^T(HA)}{N-1}+R,
$$

where $R$ is the observation-error covariance. The Kalman gain is $K=P_{xy}P_{yy}^{-1}$. For observation $y$, the deterministic update would be $x^a=x^f+K(y-Hx^f)$. A stochastic EnKF perturbs observations by samples from the error covariance and applies the update to each ensemble member. This perturbation helps represent posterior spread in a finite ensemble, but a poor random draw or small ensemble can make estimates noisy.

The innovation is $y-H\bar x$. A large innovation can indicate a surprising observation, a bad observation operator, or a forecast error. It is not automatically evidence that the model should be calibrated. Inspect innovation history, expected covariance, sensor QC, and spatial support. If an observation is from a pixel larger than the plot, applying it as though it described one plot state can create false certainty.

```python path=farm_twin/assimilation/enkf.py lines=90-109
# exact EnKF covariance and update source excerpt
```

The implementation calculates covariance from the ensemble, optionally localizes cross-covariance, draws observation perturbations, applies the innovation, and stores the analysis ensemble. It uses a matrix inverse for `P_yy`; production systems should validate dimensions, symmetry, positive definiteness, and numerical conditioning. For ill-conditioned systems, solving a linear system is usually more stable than explicitly forming an inverse. These are implementation review points, not changes made in this book-only work.

## Observation operator and units

The observation operator $H$ maps state variables into observation space. A soil moisture sensor at depth may observe a local layer or a weighted support volume; canopy imagery observes a spatially averaged reflectance-derived quantity; a harvest observation corresponds to a crop and area accumulated across a period. Treating every measurement as a direct readout of one state variable is a modeling choice. A realistic operator must encode the sensor's spatial and temporal support and any nonlinear transformation.

Units must agree across $y$, $HX$, and $R$. If $y$ is volumetric water content, the predicted observation must use the same unit, and $R$ contains squared units. If observations are correlated, diagonal $R$ is insufficient. If the filter updates constrained variables such as water content, unconstrained Gaussian updates may yield physically impossible values. Clipping can distort the posterior and water balance; use a transformation or constrained method supported by evidence, and report any correction rather than hiding it.

## Inflation and localization

A finite ensemble tends to underestimate uncertainty, especially after repeated updates. Multiplicative inflation expands anomalies around the ensemble mean: $X'=\bar x+\lambda(X-\bar x)$, where $\lambda>1$ inflates spread and $\lambda=1$ leaves it unchanged. Too much inflation can overstate uncertainty or create implausible states. Tune it with held-out observations and diagnostics, not by making a desired update larger.

Spurious correlations arise when a small ensemble estimates covariance across many weakly related state elements. Localization multiplies selected covariance entries by a distance-dependent taper. The project uses the Gaspari–Cohn fifth-order compactly supported function; correlations vanish at twice the cutoff radius. The taper requires meaningful coordinates and a scientifically defensible radius. Geographic distance is not always the right distance for a soil profile, and a cutoff chosen only to improve one test can erase real coupling. Record localization geometry, radius, and version with the run.

Localization is also not a generic cure for high dimensionality. It can reduce sampling noise but introduce bias if the true covariance extends beyond the selected range. For a small farm with few plots, a domain-specific localization graph may be more defensible than raw Euclidean distance. The project currently supports coordinates for a simple spatial taper; more complex structures require explicit research and validation.

## Ensemble size, reproducibility, and physical constraints

An ensemble is a numerical approximation, not a guaranteed sample from a correct posterior. Too few members give noisy covariance and may collapse after repeated assimilation. Reproducibility requires an explicit generator, seed, initial ensemble hash, observation-set hash, process-model version, filter settings, and update timestamp. The current `assimilate` method accepts an optional generator but creates a deterministic seed-zero generator if omitted. For reproducible caller-controlled production runs, pass a generator explicitly and record its seed; do not rely on this hidden fallback as a run identity.

The filter does not inherently enforce mass balance, nonnegative storage, or parameter bounds. After updating a state, run the domain's physical validation and record any rejection or constrained transformation. A state estimate that violates mass balance should not be silently fed into the next forecast. The filter also needs an explicit forecast step supplied by the process model; this implementation contains an analysis update, not an end-to-end farm simulator with observation scheduling, failure recovery, and storage lifecycle.

## Alternatives and trade-offs

| Method | Strength | Limitation | Suitable situation |
|---|---|---|---|
| Direct observation replacement | Simple when measurement is the state itself and quality is high | Ignores observation error and coupling | A validated sensor exactly measures one state |
| Kalman filter | Optimal linear-Gaussian update | Requires linearity and known covariance | Small linear state estimator |
| Ensemble Kalman Filter | Handles nonlinear forecast through ensemble propagation | Gaussian update approximation and finite-ensemble error | Moderate nonlinear systems with many state variables |
| Particle filter | Represents non-Gaussian distributions | Particle degeneracy and high compute in large states | Low-dimensional strongly non-Gaussian states |
| Variational assimilation | Uses optimization over a time window | Requires adjoint/gradient machinery and careful setup | Smooth differentiable models and batch observations |

No method can compensate for an unmodeled observation process or bad sensor metadata. For a sub-pixel remote-sensing input, an observation model for mixed support may matter more than switching filters.

The method should be selected with the state dimension, observation count, nonlinearity, and distribution shape in mind. A particle filter can preserve multimodality but may require far more computation. Direct replacement is reasonable only for a genuinely direct and high-quality measurement. The appropriate comparison is a validated baseline under the same observation schedule, not an assumption that the most complex filter is superior.

## Limitations and project status

The current EnKF implementation is a compact scientific utility with inflation, optional localization, an externally supplied initial ensemble, and a stochastic analysis step. Tests cover deterministic seeded behavior, localization, and input shapes. It does not itself choose a valid prior ensemble, define a farm sensor model, assimilate a real Jodhpur observation, guarantee physical constraints, or establish predictive improvement. The external ensemble parameter is a seam for future integration only. HALO internals remain unimplemented as required; no neural posterior or simulation-based inference capability is implied by this class.

A further numerical risk is use of explicit matrix inversion without a singularity or conditioning guard. Another is the default deterministic RNG when the caller omits `rng`, which makes separate omitted-seed calls repeat the same perturbation sequence. The application should provide explicit RNG and validate `R`; this book chapter documents the limitation without editing the application module. Scientific validation requires real sensor observations and a baseline comparison under a predeclared sequential evaluation protocol.

## Build-yourself labs

Complete Lab 8.1 by hand-checking the scalar covariance and innovation, then run the starter, reference, and wrong-mutant checker. Verify exact reproducibility from two generators initialized with the same seed. Complete Lab 8.2 by evaluating the taper at normalized distances 0, 1, and 2; the midpoint value is $5/24$. Confirm symmetry and support. Both tests use toy arrays and function arguments, not actual plot data. Preserve the public tests and reference implementations as separate files, with the private reference folder ignored by Git.

Run `python tools/book_labs_check.py lab8_1_scalar_enkf` and `python tools/book_labs_check.py lab8_2_localization_taper`. A successful lab check demonstrates the defined arithmetic only. It does not establish that the production filter's assumptions hold for soil moisture, canopy, or any other farm state. The later feedback and calibration chapters explain how real observations would be recorded and evaluated before a state or parameter update could be trusted.

Inspect every failure message from the checker. A starter failure is expected because it raises `NotImplementedError`; a reference failure indicates either a test or solution issue that needs investigation; a mutant pass means the tests are not distinguishing the intended behavior. Keep tolerance and expected values fixed unless a mathematical derivation shows an error in the test itself.

## Common mistakes

- Calling a posterior state estimate a new measurement.
- Updating the source observation record instead of storing an assimilation result separately.
- Forgetting that `R` has squared units or ignoring correlated measurement errors.
- Treating the observation operator as identity without checking spatial and temporal support.
- Using too small an ensemble and trusting noisy long-distance covariance.
- Inflating or localizing until the result looks plausible without held-out diagnostics.
- Ignoring physical constraints after a Gaussian analysis update.
- Omitting explicit RNG and ensemble/run metadata.
- Using future observations in an earlier forecast or in held-out evaluation.
- Equating external-ensemble support with a completed HALO inference implementation.

Another common error is to compare the posterior against a prior that was not propagated through the same forecast model. Assimilation performance should compare forecast and analysis consistently, and the observation timing must be aligned. If the sensor has a delayed timestamp or averages several hours, a same-day point measurement operator can introduce a systematic temporal mismatch.

## Key takeaways

- EnKF updates a latent state; parameter calibration estimates persistent model parameters across evidence.
- The observation operator and covariance express what a sensor measures and how uncertain it is.
- Ensemble covariance enables practical high-dimensional updates but is noisy with few members.
- Inflation and localization address ensemble deficiencies and require their own validation.
- An assimilation output remains model-derived and cannot overwrite the append-only observation.
- Explicit RNG, ensemble, model, observation, and configuration metadata are needed for replay.
- Physical constraints and mass balances must be checked after the update.
- The existing filter is a foundation and integration seam, not field-validated or HALO inference.

A reliable assimilation record contains both the prior forecast and posterior analysis, plus the observation IDs and update configuration. This allows reviewers to replay the correction and measure whether it improved future predictions. The update should be rejected or flagged if it breaks physical constraints, and its uncertainty should not be reported as calibrated without held-out evidence.

## Study questions

1. Derive the sample cross-covariance and observation covariance from an ensemble.
2. What roles do the observation operator $H$ and error covariance $R$ play?
3. Why does a stochastic EnKF perturb the observations?
4. Explain covariance inflation and one risk of choosing it too large.
5. What problem does Gaspari–Cohn localization address, and what bias can localization add?
6. Why should an assimilated state not be stored as a measured observation?
7. Which run metadata are needed to reproduce an EnKF analysis?
8. What risks arise from explicit matrix inversion and an omitted RNG argument in the current code?
9. Why is an externally supplied ensemble not the same as a completed HALO implementation?
10. How should a held-out season be treated if observations are assimilated during it?

Answers are in Appendix E1. Chapter 9 turns to FastTwin emulation, a separate way to reduce repeated simulator cost while retaining its own validation and promotion constraints.

## Source notes

The current implementation and helper are in `farm_twin/assimilation/enkf.py`; project tests are in `tests/test_assimilation.py` and interface checks in `tests/test_edition_halo_seams.py`. The mathematical outline follows the module contract and the authoritative assimilation section in the technical reference. Lab values are synthetic and hand-checkable. The statement about default RNG behavior is observed directly in the current code; this book work does not modify the filter. HALO remains outside this chapter's implementation scope.

The textbook excerpt is a source-bound view of the implemented analysis and does not imply that every recommended production safeguard already exists. The lab implementation is independent and only serves as an educational reference. An integration test or field validation would require a configured observation store and real measurements; none are claimed here. Test counts establish only that the specified numerical code paths were executed. They do not establish sensor quality, field prediction skill, or transfer to a different site. Keep those claims separated in status reports.

## Further reading

Review the original Kalman filter derivation, ensemble covariance estimation, Gaspari–Cohn localization, and stochastic EnKF diagnostics before applying the method to real observations. In the repository, compare `tests/test_assimilation.py` with the filter source and inspect how observations are stored separately from predictions. A farm deployment also needs documented sensor operators, error covariance, physical validation, and a sequential held-out evaluation. Chapter 9 describes emulator acceleration, which approximates simulator outputs rather than assimilating new observations.

Useful diagnostics include normalized innovations, rank histograms, ensemble spread versus error, and consistency of predicted observation covariance. Check that localization preserves symmetry or the expected covariance properties in the formulation being used. For real measurements, also document units, sensor calibration, depth, time averaging, and spatial support before constructing `H` and `R`. If a satellite product aggregates over a larger cell than the plot, the observation should carry that support and uncertainty into the state update. Treating the cell mean as exact plot truth is a scale error that no Kalman gain can fix.
