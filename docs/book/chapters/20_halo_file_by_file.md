# 20 — HALO file by file: a coding guide

## What you will learn

This chapter is a source-grounded implementation map for the HALO skeleton. It explains where each module belongs, how its contracts connect to the rest of the repository, and how to turn each stub into a tested implementation without confusing a complete-looking interface with working science. The AST inventory contains 107 callable signatures, of which 77 are marked as stubs, so a changed skeleton is visible. The HALO source tree is read only for this book task. The generic labs remain under `docs/book/labs/` and none is copied into HALO. The chapter is a coding guide, not a claim of readiness; educational examples are not production imports. Its primary use is to help a future implementer turn a high-level model specification into small numerical contracts, reproducible code, and integration gates. A reader should finish able to locate an obligation in the skeleton and identify what evidence would be needed before claiming it is complete.

## Prerequisites

Read Chapters 18 and 19 for simulation-based inference and set encoders. You should understand Python type annotations, NumPy generators, tensor shapes, Bayes' rule, posterior predictive checks, and the difference between an API protocol and an implementation. A `Protocol` describes a structural interface; it does not prove that a concrete implementation satisfies the interface's scientific assumptions. Before editing a future implementation, run focused tests and identify model versions, fixtures, provenance contracts, and stochastic seeds. Treat an equation in a stub docstring as a requirement that still needs verification against the technical reference. A useful habit is to draw every data object with its shape and unit at each module boundary. Track the random-number generator too, because reproducibility depends on which component consumes draws and in what order. Readers should also be comfortable reading a pytest failure, interpreting an exception traceback, and distinguishing a numerical tolerance from a scientific acceptance criterion. When these ideas are unfamiliar, revisit the matching earlier chapter before treating the exercise as an implementation recipe.

## Labs in this chapter

Eight toy milestone labs are indexed below as M0 through M7. They use generic simulators and small arrays, never the project HALO modules. They are deliberately scoped to test mathematical and software contracts, not field accuracy. Appendix H contains commands and environment setup. A lab passing its starter/reference/mutant gate means its tests reject an unimplemented function, accept one local reference, and detect one selected defect. It does not test every possible defect, prove scientific assumptions, or supply HALO implementation code. The toy tasks follow the milestone order: prior generation, baseline posterior, set encoding, group pooling, discrepancy, design, pixel mixing, and orchestration. They let the learner expose local mathematical and programming errors before interpreting results from a larger pipeline. Every reference is kept outside version control, and the public starter intentionally remains incomplete. Learners should implement each task independently and use the graded hints only when stuck. Each practice result belongs in a learner notebook or local run record and must be labelled synthetic.

## Chapter in brief

HALO is organized as a milestone sequence that starts with priors, context, weather, observation generation, and the pinned crop simulator wrapper. A proof-of-concept baseline and posterior diagnostics precede neural amortization. Tokenization, attention, density heads, and training form the architecture stage, followed by hierarchical pooling and explicit discrepancy checks. Design ranks measurements; PlotPure addresses the special geometry of sub-pixel observations; online inference and artifact registration come last. The module sequence expresses dependencies, not evidence of readiness. A stub signature establishes a contract surface only. Every implementation must be checked against the model specification, validated on the named fixture, tested under realistic missingness and season-blocked evaluation, and passed through the existing promotion gate before any operational use. Earlier gates localize failure: M0 can be tested without neural training, while later training cannot be interpreted until simulated evidence and splits are trustworthy. Code existence, test success, integration, and external scientific validation remain separate statuses.

## 20.1 Map and build order

The source roadmap is recorded in `farm_twin/halo/README_HALO.md` and its checklist is in `farm_twin/halo/IMPLEMENTATION_CHECKLIST.md`. The milestones and modules are summarized below. Build order follows the checklist; M5 and M6 branch after discrepancy work, and both must satisfy their contracts before M7.

| Milestone | Modules | Depends on | Gate before advancing |
|---|---|---|---|

| M0 | types, config, interfaces, prior, context, obs_process, simulator wrapper | Depends on prior milestone and its gates | complete all listed function and integration tests before advancing |
| M1 | PoC baseline, diagnostics | Depends on prior milestone and its gates | complete all listed function and integration tests before advancing |
| M2 | tokenizer, encoder, flows, train | Depends on prior milestone and its gates | complete all listed function and integration tests before advancing |
| M3 | hierarchy | Depends on prior milestone and its gates | complete all listed function and integration tests before advancing |
| M4 | discrepancy, external audits | Depends on prior milestone and its gates | complete all listed function and integration tests before advancing |
| M5 | design | Depends on prior milestone and its gates | complete all listed function and integration tests before advancing |
| M6 | PlotPure geometry, mixtures, priors, unmixing, operator, baselines | Depends on prior milestone and its gates | complete all listed function and integration tests before advancing |
| M7 | online inference, registry | Depends on prior milestone and its gates | complete all listed function and integration tests before advancing |

The interface and configuration modules are prerequisites shared by all later stages. The milestone labels in the checklist are the authoritative build order; the remaining path dependencies are captured by import relationships and the `READS` notes in each function docstring. Each milestone should be executed only after its previous gate is met. M5 and M6 are parallel research branches, while M7 depends on tested results from both rather than merely on their files being present.

## Dependency graph

```text path=docs/book/chapters/20_halo_file_by_file.md illustrative
M0 prior/context/weather/observation process/simulator
  -> M1 baseline and diagnostics
  -> M2 tokenizer / set encoder / posterior heads / training
  -> M3 hierarchy -> M4 discrepancy, typicality, conformal and audit
  -> M5 measurement design -----------------------+
  -> M6 PlotPure sub-pixel operator --------------+-> M7 online inference and registry
```

The graph is a conceptual rendering of the repository checklist, not a statement that these modules currently run. HALO internal functions remain stubs. The arrows express data and acceptance dependencies; they do not imply that every later module imports every earlier module directly. M5 and M6 are separate research tracks with different data and failure modes, converging only downstream where provenance and uncertainty can be preserved together. For example, plot-level cover may become one observation modality for inference, but its pixel mixture model, spatial support, and observation uncertainty remain distinct from the crop simulator's latent state. A connected pipeline must carry those distinct meanings through interfaces instead of coercing them into an unlabeled shared vector.

## 20.2 farm_twin/halo/context.py — M0

Samples static environmental context and season-preserving weather forcing, then normalizes context features. It bridges regional and plot evidence to simulation while keeping weather chronology intact.

For context.py, the AST record is authoritative for public names, annotations, defaults, and return types. Its docstrings supply algorithms where specified. This source-aware treatment intentionally distinguishes documented details from unresolved contracts: if an input shape, physical unit, configuration field, or validation threshold is omitted, it is not inferred from the name. Confirm that detail from the relevant specification and add it to the interface and tests before implementation.

| Function or method | Exact extracted signature | Stub status | Contract summary | Source line |
|---|---|---|---|---:|

| `sample_context` | `sample_context(zone_metadata: dict[str, Any], rng: np.random.Generator) -> dict[str, float]` | stub | Contract summary not recorded in this callable's docstring. | 37 |

| `sample_weather_scenario` | `sample_weather_scenario(weather_pool: list[Any], site_coords: tuple[float, float], rng: np.random.Generator, method: str = 'historical_replay') -> Any` | stub | Contract summary not recorded in this callable's docstring. | 83 |

| `build_context_vector` | `build_context_vector(context_dict: dict[str, float]) -> NDArray[Any]` | stub | Contract summary not recorded in this callable's docstring. | 124 |


**Coding guide — `sample_context` (source line 37; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: Saxton-Rawls PTF (Master Ref E6.1–E6.5) Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `sample_context` according to its recorded sequence: 1 Draw sand and clay fractions from plausible regional distribution (Jodhpur sandy loam).
    2 Compute hydraulic properties via Saxton-Rawls pedotransfer functions.
    3 Sample slope and aspect within site terrain bounds.
    4 Assemble normalized dictionary. Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig.e_z_dim=256 Tests named by the stub: tests/halo/test_benchmarks.py::test_context_generation. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `sample_context` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M0 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**Coding guide — `sample_weather_scenario` (source line 83; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: Preserves seasonal covariance: Cov(T_t, P_t, Rs_t) without artificial synthetic uncoupling. Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `sample_weather_scenario` according to its recorded sequence: 1 If method is "historical_replay", sample a complete season uniformly from weather_pool.
    2 If method is "block_bootstrap", sample multi-day blocks preserving auto-correlation.
    3 Validate that no negative precipitation or unphysical solar radiation exists.
    4 Return formatted sequence. Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig.weather_perceiver_latents=8 Tests named by the stub: tests/halo/test_benchmarks.py::test_weather_sampling. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `sample_weather_scenario` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M0 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**Coding guide — `build_context_vector` (source line 124; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: c_i = (x_i - mu_i) / sigma_i Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `build_context_vector` according to its recorded sequence: 1 Extract features in canonical alphabetical order.
    2 Apply z-score standardization using training distribution moments.
    3 Return 1D float32 array. Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig.e_z_dim=256 Tests named by the stub: tests/halo/test_benchmarks.py::test_context_encoding. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `build_context_vector` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M0 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**File-level definition of done.** All functions meet their individual gates; public module contracts have integration tests; parameter and model artifacts record versions and hashes; seeded runs are reproducible; failures are visible to callers; and scientific validation is reported separately from unit-test status.

## 20.2 farm_twin/halo/design.py — M5

Ranks candidate measurements using expected information gain, expected value of sample information, and identifiability alerts. Feasibility and decision value must be included; information gain alone does not justify an impractical measurement.

For design.py, the AST record is authoritative for public names, annotations, defaults, and return types. Its docstrings supply algorithms where specified. This source-aware treatment intentionally distinguishes documented details from unresolved contracts: if an input shape, physical unit, configuration field, or validation threshold is omitted, it is not inferred from the name. Confirm that detail from the relevant specification and add it to the interface and tests before implementation.

| Function or method | Exact extracted signature | Stub status | Contract summary | Source line |
|---|---|---|---|---:|

| `compute_eig_bound` | `compute_eig_bound(candidates: list[MeasurementCandidate], posterior: PosteriorResult, n_mc: int = 128) -> list[float]` | stub | Contract summary not recorded in this callable's docstring. | 39 |

| `compute_evsi` | `compute_evsi(candidates: list[MeasurementCandidate], posterior: PosteriorResult, emulator: Any, utility_fn: Any) -> list[float]` | stub | Contract summary not recorded in this callable's docstring. | 78 |

| `rank_measurements_greedy` | `rank_measurements_greedy(candidates: list[MeasurementCandidate], posterior: PosteriorResult, emulator: Any, utility_fn: Any, max_recommendations: int = 3) -> list[RankedMeasurement]` | stub | Contract summary not recorded in this callable's docstring. | 120 |

| `detect_identifiability_alerts` | `detect_identifiability_alerts(posterior: PosteriorResult, prior_specs: list[Any], min_contraction_pct: float = 20.0) -> list[str]` | stub | Contract summary not recorded in this callable's docstring. | 166 |


**Coding guide — `compute_eig_bound` (source line 39; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: E5.9: EIG(xi) = I(theta; Y_xi) >= E_{theta, y} [ log q_phi(theta | y_xi) - log p(theta) ] Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `compute_eig_bound` according to its recorded sequence: 1 For each candidate measurement action xi:
    2 Sample synthetic future measurement observations y_xi from forward model under current posterior draws.
    3 Evaluate amortized flow posterior log density log q_phi(theta | y_xi).
    4 Compute mutual information lower bound E[log q - log p].
    5 Return list of EIG estimates. Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig.n_posterior_draws=256 Tests named by the stub: tests/halo/test_benchmarks.py::test_eig_computation. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `compute_eig_bound` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M5 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**Coding guide — `compute_evsi` (source line 78; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: E5.11: EVSI(xi) = E_{y_xi} [ max_a E_{theta | y_xi} [ U(a, theta) ] ] - max_a E_theta [ U(a, theta) ] Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `compute_evsi` according to its recorded sequence: 1 Compute baseline expected utility of optimal action under current posterior.
    2 For each candidate, sample preposterior observations y_xi.
    3 Compute conditional posterior expected utility across candidate management decisions.
    4 Take expectation over preposterior draws and subtract baseline utility.
    5 Return EVSI list. Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig Tests named by the stub: tests/halo/test_benchmarks.py::test_evsi_computation. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `compute_evsi` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M5 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**Coding guide — `rank_measurements_greedy` (source line 120; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: Algorithm 3:
    NetValue(xi) = EVSI(xi) - Cost(xi) - lambda_labour * Labour(xi) Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `rank_measurements_greedy` according to its recorded sequence: 1 Call compute_eig_bound for all candidates.
    2 Call compute_evsi for all candidates.
    3 Detect unidentifiable parameters via detect_identifiability_alerts.
    4 Compute net value deducting direct cost and labour.
    5 Sort candidates by net value descending.
    6 Package top-k into RankedMeasurement models with plain-language reasons. Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig Tests named by the stub: tests/halo/test_benchmarks.py::test_greedy_ranking_algorithm. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `rank_measurements_greedy` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M5 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**Coding guide — `detect_identifiability_alerts` (source line 166; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: Contraction = (1 - sigma_post / sigma_prior) * 100%
    Alert if Contraction < 20.0% Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `detect_identifiability_alerts` according to its recorded sequence: 1 For each parameter, compare posterior marginal std with prior std.
    2 Compute percentage contraction.
    3 If contraction < min_contraction_pct, generate alert stating data cannot identify parameter.
    4 Return list of alerts. Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig Tests named by the stub: tests/halo/test_benchmarks.py::test_identifiability_alert_detection. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `detect_identifiability_alerts` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M5 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**File-level definition of done.** All functions meet their individual gates; public module contracts have integration tests; parameter and model artifacts record versions and hashes; seeded runs are reproducible; failures are visible to callers; and scientific validation is reported separately from unit-test status.

## 20.2 farm_twin/halo/diagnostics.py — M1

Implements posterior calibration, coverage, classifier two-sample, and amortization diagnostics. Each statistic answers a different question; a single aggregate score cannot certify a posterior.

For diagnostics.py, the AST record is authoritative for public names, annotations, defaults, and return types. Its docstrings supply algorithms where specified. This source-aware treatment intentionally distinguishes documented details from unresolved contracts: if an input shape, physical unit, configuration field, or validation threshold is omitted, it is not inferred from the name. Confirm that detail from the relevant specification and add it to the interface and tests before implementation.

| Function or method | Exact extracted signature | Stub status | Contract summary | Source line |
|---|---|---|---|---:|

| `compute_sbc_ranks` | `compute_sbc_ranks(posterior_draws: NDArray[Any], ground_truth: NDArray[Any]) -> NDArray[Any]` | stub | Contract summary not recorded in this callable's docstring. | 44 |

| `compute_tarp_coverage` | `compute_tarp_coverage(posterior_draws: NDArray[Any], ground_truth: NDArray[Any], alpha_grid: NDArray[Any] | None = None) -> tuple[NDArray[Any], float]` | stub | Contract summary not recorded in this callable's docstring. | 77 |

| `compute_c2st` | `compute_c2st(samples_flow: NDArray[Any], samples_mcmc: NDArray[Any]) -> float` | stub | Contract summary not recorded in this callable's docstring. | 114 |

| `compute_amortisation_gap` | `compute_amortisation_gap(flow_log_prob: float, mcmc_log_prob: float) -> float` | stub | Contract summary not recorded in this callable's docstring. | 148 |

| `evaluate_diagnostics_suite` | `evaluate_diagnostics_suite(eval_results: dict[str, Any], config: HaloConfig) -> dict[str, Any]` | stub | Contract summary not recorded in this callable's docstring. | 181 |


**Coding guide — `compute_sbc_ranks` (source line 44; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: E5.15: r_{i, j} = sum_{m=1}^M 1[theta^{(m)}_{i, j} < theta^*_{i, j}] Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `compute_sbc_ranks` according to its recorded sequence: 1 For each evaluation trial i and parameter dimension j, compare draws against true value.
    2 Sum indicator flags where draw < truth.
    3 Return integer rank array. Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig Tests named by the stub: tests/halo/test_benchmarks.py::test_sbc_rank_computation. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `compute_sbc_ranks` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M1 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**Coding guide — `compute_tarp_coverage` (source line 77; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: TARP coverage C(alpha) = P(truth in credible region of volume alpha). Target: |C(alpha) - alpha| <= 0.05. Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `compute_tarp_coverage` according to its recorded sequence: 1 Pick random reference points in parameter space.
    2 Compute distances from samples and truth to reference points.
    3 Evaluate empirical fraction of true points contained within alpha-credible contours.
    4 Return coverage curve and max error. Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig Tests named by the stub: tests/halo/test_benchmarks.py::test_tarp_coverage_metric. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `compute_tarp_coverage` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M1 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**Coding guide — `compute_c2st` (source line 114; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: The source stub explicitly flags this formulation for specification lookup; do not implement it until resolved against the cited technical reference. Source note: compute_c2st formulation. Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `compute_c2st` according to its recorded sequence: 1 Assign label 0 to flow samples, 1 to MCMC samples.
    2 Split data 50/50 into train and test sets.
    3 Train a gradient-boosted tree or MLP classifier.
    4 Return test classification accuracy. Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig Tests named by the stub: tests/halo/test_benchmarks.py::test_c2st_metric. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `compute_c2st` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M1 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**Coding guide — `compute_amortisation_gap` (source line 148; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: The source stub explicitly flags this formulation for specification lookup; do not implement it until resolved against the cited technical reference. Source note: compute_amortisation_gap formulation. Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `compute_amortisation_gap` according to its recorded sequence: 1 Validate inputs.
        2 Execute forward transformation.
        3 Return result. Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig Tests named by the stub: tests/halo/test_benchmarks.py. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `compute_amortisation_gap` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M1 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**Coding guide — `evaluate_diagnostics_suite` (source line 181; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: The source stub explicitly flags this formulation for specification lookup; do not implement it until resolved against the cited technical reference. Source note: evaluate_diagnostics_suite formulation. Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `evaluate_diagnostics_suite` according to its recorded sequence: 1 Validate inputs.
        2 Execute forward transformation.
        3 Return result. Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig Tests named by the stub: tests/halo/test_benchmarks.py. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `evaluate_diagnostics_suite` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M1 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**File-level definition of done.** All functions meet their individual gates; public module contracts have integration tests; parameter and model artifacts record versions and hashes; seeded runs are reproducible; failures are visible to callers; and scientific validation is reported separately from unit-test status.

## 20.2 farm_twin/halo/discrepancy.py — M4

Represents simulator discrepancy, typicality checks, conformal intervals, and cross-simulator audits. It must expose model mismatch and supported-domain limits rather than hide them in a more confident posterior.

For discrepancy.py, the AST record is authoritative for public names, annotations, defaults, and return types. Its docstrings supply algorithms where specified. This source-aware treatment intentionally distinguishes documented details from unresolved contracts: if an input shape, physical unit, configuration field, or validation threshold is omitted, it is not inferred from the name. Confirm that detail from the relevant specification and add it to the interface and tests before implementation.

| Function or method | Exact extracted signature | Stub status | Contract summary | Source line |
|---|---|---|---|---:|

| `sample_discrepancy` | `sample_discrepancy(rng: np.random.Generator, n_samples: int = 1) -> dict[str, Any]` | stub | Contract summary not recorded in this callable's docstring. | 42 |

| `apply_discrepancy` | `apply_discrepancy(clean_trajectory: dict[str, Any], delta: dict[str, Any]) -> dict[str, Any]` | stub | Contract summary not recorded in this callable's docstring. | 88 |

| `TypicalityGate.__init__` | `TypicalityGate.__init__(self: None, percentile_threshold: float = 0.99) -> None` | implemented helper | Contract summary not recorded in this callable's docstring. | 132 |

| `TypicalityGate.fit` | `TypicalityGate.fit(self: None, training_summary_stats: NDArray[Any]) -> None` | stub | Contract summary not recorded in this callable's docstring. | 136 |

| `TypicalityGate.evaluate` | `TypicalityGate.evaluate(self: None, obs_summary_stats: NDArray[Any]) -> tuple[bool, float]` | stub | Contract summary not recorded in this callable's docstring. | 165 |

| `ConformalWrapper.__init__` | `ConformalWrapper.__init__(self: None, alpha: float = 0.1) -> None` | implemented helper | Contract summary not recorded in this callable's docstring. | 206 |

| `ConformalWrapper.calibrate` | `ConformalWrapper.calibrate(self: None, residuals: NDArray[Any], season_ids: NDArray[Any]) -> float` | stub | Contract summary not recorded in this callable's docstring. | 210 |

| `ConformalWrapper.predict_intervals` | `ConformalWrapper.predict_intervals(self: None, raw_intervals: tuple[NDArray[Any], NDArray[Any]], q_hat: float) -> tuple[NDArray[Any], NDArray[Any]]` | stub | Contract summary not recorded in this callable's docstring. | 244 |

| `CrossSimulatorAudit.__init__` | `CrossSimulatorAudit.__init__(self: None) -> None` | implemented helper | Contract summary not recorded in this callable's docstring. | 281 |

| `CrossSimulatorAudit.audit` | `CrossSimulatorAudit.audit(self: None, source_simulator: str, target_simulator: str, parameter_set: dict[str, float]) -> dict[str, Any]` | stub | Contract summary not recorded in this callable's docstring. | 284 |


**Coding guide — `sample_discrepancy` (source line 42; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation:  Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `sample_discrepancy` according to its recorded sequence: 1 Draw yield bias from log-normal.
    2 Draw timing error days from uniform.
    3 Draw stress multiplier from uniform [0.7, 1.3].
    4 Draw sensor bias from normal(0, 0.03).
    5 Package into dictionary. Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig.discrepancy_yield_bias_log_sigma=0.10, HaloConfig.discrepancy_timing_error_days=7.5 Tests named by the stub: tests/halo/test_benchmarks.py::test_discrepancy_prior_sampling. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `sample_discrepancy` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M4 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**Coding guide — `apply_discrepancy` (source line 88; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: The source stub explicitly flags this formulation for specification lookup; do not implement it until resolved against the cited technical reference. Source note: apply_discrepancy formulation. Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `apply_discrepancy` according to its recorded sequence: 1 Shift phenological timing dates by delta['timing_shift_days'].
    2 Scale stress multipliers by delta['stress_distortion'].
    3 Multiply final yield by exp(delta['yield_bias_log']).
    4 Add sensor bias to observations. Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig: discrepancy settings. Tests named by the stub: tests/halo/test_benchmarks.py. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `apply_discrepancy` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M4 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**Implemented helper `TypicalityGate.__init__`.** This callable is not flagged as a `NotImplementedError` stub by the AST check. Its exact current signature is in the table; preserve its behavior and add a focused regression test before any change. This status is a source inspection result, not scientific validation.


**Coding guide — `TypicalityGate.fit` (source line 136; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: The source stub explicitly flags this formulation for specification lookup; do not implement it until resolved against the cited technical reference. Source note: fit formulation. Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `TypicalityGate.fit` according to its recorded sequence: 1 Validate inputs.
    2 Execute forward transformation.
    3 Return result. Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig Tests named by the stub: tests/halo/test_benchmarks.py. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `TypicalityGate.fit` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M4 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**Coding guide — `TypicalityGate.evaluate` (source line 165; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: The source stub explicitly flags this formulation for specification lookup; do not implement it until resolved against the cited technical reference. Source note: evaluate formulation. Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `TypicalityGate.evaluate` according to its recorded sequence: 1 Validate inputs.
    2 Execute forward transformation.
    3 Return result. Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig Tests named by the stub: tests/halo/test_benchmarks.py. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `TypicalityGate.evaluate` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M4 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**Implemented helper `ConformalWrapper.__init__`.** This callable is not flagged as a `NotImplementedError` stub by the AST check. Its exact current signature is in the table; preserve its behavior and add a focused regression test before any change. This status is a source inspection result, not scientific validation.


**Coding guide — `ConformalWrapper.calibrate` (source line 210; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: The source stub explicitly flags this formulation for specification lookup; do not implement it until resolved against the cited technical reference. Source note: calibrate formulation. Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `ConformalWrapper.calibrate` according to its recorded sequence: 1 Validate inputs.
    2 Execute forward transformation.
    3 Return result. Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig Tests named by the stub: tests/halo/test_benchmarks.py. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `ConformalWrapper.calibrate` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M4 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**Coding guide — `ConformalWrapper.predict_intervals` (source line 244; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: The source stub explicitly flags this formulation for specification lookup; do not implement it until resolved against the cited technical reference. Source note: predict_intervals formulation. Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `ConformalWrapper.predict_intervals` according to its recorded sequence: 1 Validate inputs.
    2 Execute forward transformation.
    3 Return result. Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig Tests named by the stub: tests/halo/test_benchmarks.py. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `ConformalWrapper.predict_intervals` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M4 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**Implemented helper `CrossSimulatorAudit.__init__`.** This callable is not flagged as a `NotImplementedError` stub by the AST check. Its exact current signature is in the table; preserve its behavior and add a focused regression test before any change. This status is a source inspection result, not scientific validation.


**Coding guide — `CrossSimulatorAudit.audit` (source line 284; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: The source stub explicitly flags this formulation for specification lookup; do not implement it until resolved against the cited technical reference. Source note: audit formulation. Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `CrossSimulatorAudit.audit` according to its recorded sequence: 1 Validate inputs.
    2 Execute forward transformation.
    3 Return result. Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig Tests named by the stub: tests/halo/test_benchmarks.py. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `CrossSimulatorAudit.audit` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M4 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**File-level definition of done.** All functions meet their individual gates; public module contracts have integration tests; parameter and model artifacts record versions and hashes; seeded runs are reproducible; failures are visible to callers; and scientific validation is reported separately from unit-test status.

## 20.2 farm_twin/halo/encoder.py — M2

Maps variable-sized observation and context sets into fixed-dimensional representations using attention, inducing points, pooling, and context modulation. Its tensor axes and mask contracts must be stated and tested at every boundary.

For encoder.py, the AST record is authoritative for public names, annotations, defaults, and return types. Its docstrings supply algorithms where specified. This source-aware treatment intentionally distinguishes documented details from unresolved contracts: if an input shape, physical unit, configuration field, or validation threshold is omitted, it is not inferred from the name. Confirm that detail from the relevant specification and add it to the interface and tests before implementation.

| Function or method | Exact extracted signature | Stub status | Contract summary | Source line |
|---|---|---|---|---:|

| `MultiheadAttentionBlock.__init__` | `MultiheadAttentionBlock.__init__(self: None, d_model: int = 128, n_heads: int = 4) -> None` | implemented helper | Contract summary not recorded in this callable's docstring. | 51 |

| `MultiheadAttentionBlock.forward` | `MultiheadAttentionBlock.forward(self: None, x: Any, y: Any, mask: Any = None) -> Any` | stub | Contract summary not recorded in this callable's docstring. | 55 |

| `InducedSetAttentionBlock.__init__` | `InducedSetAttentionBlock.__init__(self: None, d_model: int = 128, n_inducing: int = 16, n_heads: int = 4) -> None` | implemented helper | Contract summary not recorded in this callable's docstring. | 98 |

| `InducedSetAttentionBlock.forward` | `InducedSetAttentionBlock.forward(self: None, x: Any, pad_mask: Any = None) -> Any` | stub | Contract summary not recorded in this callable's docstring. | 103 |

| `PoolingByMultiheadAttention.__init__` | `PoolingByMultiheadAttention.__init__(self: None, d_model: int = 128, n_seeds: int = 4, n_heads: int = 4) -> None` | implemented helper | Contract summary not recorded in this callable's docstring. | 143 |

| `PoolingByMultiheadAttention.forward` | `PoolingByMultiheadAttention.forward(self: None, x: Any, pad_mask: Any = None) -> Any` | stub | Contract summary not recorded in this callable's docstring. | 148 |

| `ContextEncoderFiLM.__init__` | `ContextEncoderFiLM.__init__(self: None, context_dim: int, d_model: int = 128) -> None` | implemented helper | Contract summary not recorded in this callable's docstring. | 189 |

| `ContextEncoderFiLM.forward` | `ContextEncoderFiLM.forward(self: None, c_z: Any) -> tuple[Any, Any]` | stub | Contract summary not recorded in this callable's docstring. | 193 |

| `WeatherEncoderPerceiver.__init__` | `WeatherEncoderPerceiver.__init__(self: None, weather_features: int = 6, n_latents: int = 8, d_model: int = 128) -> None` | implemented helper | Contract summary not recorded in this callable's docstring. | 232 |

| `WeatherEncoderPerceiver.forward` | `WeatherEncoderPerceiver.forward(self: None, weather_seq: Any) -> Any` | stub | Contract summary not recorded in this callable's docstring. | 237 |

| `SetEncoder.__init__` | `SetEncoder.__init__(self: None, config: Any = None) -> None` | implemented helper | Contract summary not recorded in this callable's docstring. | 276 |

| `SetEncoder.forward` | `SetEncoder.forward(self: None, tokens: Any, pad_mask: Any, context_c_z: Any, weather_w: Any) -> Any` | stub | Contract summary not recorded in this callable's docstring. | 285 |


**Implemented helper `MultiheadAttentionBlock.__init__`.** This callable is not flagged as a `NotImplementedError` stub by the AST check. Its exact current signature is in the table; preserve its behavior and add a focused regression test before any change. This status is a source inspection result, not scientific validation.


**Coding guide — `MultiheadAttentionBlock.forward` (source line 55; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: The source stub explicitly flags this formulation for specification lookup; do not implement it until resolved against the cited technical reference. Source note: forward formulation. Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `MultiheadAttentionBlock.forward` according to its recorded sequence: 1 Validate inputs.
    2 Execute forward transformation.
    3 Return result. Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig Tests named by the stub: tests/halo/test_benchmarks.py. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `MultiheadAttentionBlock.forward` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M2 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**Implemented helper `InducedSetAttentionBlock.__init__`.** This callable is not flagged as a `NotImplementedError` stub by the AST check. Its exact current signature is in the table; preserve its behavior and add a focused regression test before any change. This status is a source inspection result, not scientific validation.


**Coding guide — `InducedSetAttentionBlock.forward` (source line 103; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: The source stub explicitly flags this formulation for specification lookup; do not implement it until resolved against the cited technical reference. Source note: forward formulation. Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `InducedSetAttentionBlock.forward` according to its recorded sequence: 1 Validate inputs.
    2 Execute forward transformation.
    3 Return result. Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig Tests named by the stub: tests/halo/test_benchmarks.py. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `InducedSetAttentionBlock.forward` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M2 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**Implemented helper `PoolingByMultiheadAttention.__init__`.** This callable is not flagged as a `NotImplementedError` stub by the AST check. Its exact current signature is in the table; preserve its behavior and add a focused regression test before any change. This status is a source inspection result, not scientific validation.


**Coding guide — `PoolingByMultiheadAttention.forward` (source line 148; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: The source stub explicitly flags this formulation for specification lookup; do not implement it until resolved against the cited technical reference. Source note: forward formulation. Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `PoolingByMultiheadAttention.forward` according to its recorded sequence: 1 Validate inputs.
    2 Execute forward transformation.
    3 Return result. Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig Tests named by the stub: tests/halo/test_benchmarks.py. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `PoolingByMultiheadAttention.forward` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M2 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**Implemented helper `ContextEncoderFiLM.__init__`.** This callable is not flagged as a `NotImplementedError` stub by the AST check. Its exact current signature is in the table; preserve its behavior and add a focused regression test before any change. This status is a source inspection result, not scientific validation.


**Coding guide — `ContextEncoderFiLM.forward` (source line 193; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: The source stub explicitly flags this formulation for specification lookup; do not implement it until resolved against the cited technical reference. Source note: forward formulation. Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `ContextEncoderFiLM.forward` according to its recorded sequence: 1 Validate inputs.
    2 Execute forward transformation.
    3 Return result. Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig Tests named by the stub: tests/halo/test_benchmarks.py. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `ContextEncoderFiLM.forward` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M2 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**Implemented helper `WeatherEncoderPerceiver.__init__`.** This callable is not flagged as a `NotImplementedError` stub by the AST check. Its exact current signature is in the table; preserve its behavior and add a focused regression test before any change. This status is a source inspection result, not scientific validation.


**Coding guide — `WeatherEncoderPerceiver.forward` (source line 237; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: The source stub explicitly flags this formulation for specification lookup; do not implement it until resolved against the cited technical reference. Source note: forward formulation. Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `WeatherEncoderPerceiver.forward` according to its recorded sequence: 1 Validate inputs.
    2 Execute forward transformation.
    3 Return result. Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig Tests named by the stub: tests/halo/test_benchmarks.py. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `WeatherEncoderPerceiver.forward` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M2 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**Implemented helper `SetEncoder.__init__`.** This callable is not flagged as a `NotImplementedError` stub by the AST check. Its exact current signature is in the table; preserve its behavior and add a focused regression test before any change. This status is a source inspection result, not scientific validation.


**Coding guide — `SetEncoder.forward` (source line 285; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: The source stub explicitly flags this formulation for specification lookup; do not implement it until resolved against the cited technical reference. Source note: forward formulation. Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `SetEncoder.forward` according to its recorded sequence: 1 Project raw tokens from d_tok to d_model.
    2 Apply 4 successive ISAB layers with pad_mask.
    3 Modulate token activations via FiLM parameters from context_c_z.
    4 Aggregate tokens using PMA into fixed seeds.
    5 Compress weather series using WeatherEncoderPerceiver.
    6 Concatenate pooled tokens, context, and weather representations.
    7 Pass through final projection MLP to obtain e_z. Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig: d_model=128, n_isab_layers=4, n_inducing_points=16, e_z_dim=256. Tests named by the stub: tests/halo/test_encoder.py::test_permutation_invariance_and_masking. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `SetEncoder.forward` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M2 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**File-level definition of done.** All functions meet their individual gates; public module contracts have integration tests; parameter and model artifacts record versions and hashes; seeded runs are reproducible; failures are visible to callers; and scientific validation is reported separately from unit-test status.

## 20.2 farm_twin/halo/flows.py — M2

Provides conditional density heads for spline normalizing flows and flow matching. These heads define the learned posterior representation and must return correctly normalized log densities and samples within parameter support.

For flows.py, the AST record is authoritative for public names, annotations, defaults, and return types. Its docstrings supply algorithms where specified. This source-aware treatment intentionally distinguishes documented details from unresolved contracts: if an input shape, physical unit, configuration field, or validation threshold is omitted, it is not inferred from the name. Confirm that detail from the relevant specification and add it to the interface and tests before implementation.

| Function or method | Exact extracted signature | Stub status | Contract summary | Source line |
|---|---|---|---|---:|

| `PosteriorHead.log_prob` | `PosteriorHead.log_prob(self: None, theta: Any, e_z: Any) -> Any` | implemented helper | Contract summary not recorded in this callable's docstring. | 38 |

| `PosteriorHead.sample` | `PosteriorHead.sample(self: None, e_z: Any, n_samples: int = 256) -> Any` | implemented helper | Contract summary not recorded in this callable's docstring. | 50 |

| `PosteriorHead.loss` | `PosteriorHead.loss(self: None, theta: Any, e_z: Any) -> Any` | implemented helper | Contract summary not recorded in this callable's docstring. | 62 |

| `SplineFlowHead.__init__` | `SplineFlowHead.__init__(self: None, d_theta: int = 8, e_z_dim: int = 256, config: Any = None) -> None` | implemented helper | Contract summary not recorded in this callable's docstring. | 85 |

| `SplineFlowHead.log_prob` | `SplineFlowHead.log_prob(self: None, theta: Any, e_z: Any) -> Any` | stub | Contract summary not recorded in this callable's docstring. | 91 |

| `SplineFlowHead.sample` | `SplineFlowHead.sample(self: None, e_z: Any, n_samples: int = 256) -> Any` | stub | Contract summary not recorded in this callable's docstring. | 123 |

| `SplineFlowHead.loss` | `SplineFlowHead.loss(self: None, theta: Any, e_z: Any) -> Any` | stub | Contract summary not recorded in this callable's docstring. | 153 |

| `FlowMatchingHead.__init__` | `FlowMatchingHead.__init__(self: None, d_theta: int = 8, e_z_dim: int = 256, config: Any = None) -> None` | implemented helper | Contract summary not recorded in this callable's docstring. | 194 |

| `FlowMatchingHead.log_prob` | `FlowMatchingHead.log_prob(self: None, theta: Any, e_z: Any) -> Any` | stub | Contract summary not recorded in this callable's docstring. | 199 |

| `FlowMatchingHead.sample` | `FlowMatchingHead.sample(self: None, e_z: Any, n_samples: int = 256) -> Any` | stub | Contract summary not recorded in this callable's docstring. | 230 |

| `FlowMatchingHead.loss` | `FlowMatchingHead.loss(self: None, theta: Any, e_z: Any) -> Any` | stub | Contract summary not recorded in this callable's docstring. | 260 |


**Implemented helper `PosteriorHead.log_prob`.** This callable is not flagged as a `NotImplementedError` stub by the AST check. Its exact current signature is in the table; preserve its behavior and add a focused regression test before any change. This status is a source inspection result, not scientific validation.


**Implemented helper `PosteriorHead.sample`.** This callable is not flagged as a `NotImplementedError` stub by the AST check. Its exact current signature is in the table; preserve its behavior and add a focused regression test before any change. This status is a source inspection result, not scientific validation.


**Implemented helper `PosteriorHead.loss`.** This callable is not flagged as a `NotImplementedError` stub by the AST check. Its exact current signature is in the table; preserve its behavior and add a focused regression test before any change. This status is a source inspection result, not scientific validation.


**Implemented helper `SplineFlowHead.__init__`.** This callable is not flagged as a `NotImplementedError` stub by the AST check. Its exact current signature is in the table; preserve its behavior and add a focused regression test before any change. This status is a source inspection result, not scientific validation.


**Coding guide — `SplineFlowHead.log_prob` (source line 91; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: The source stub explicitly flags this formulation for specification lookup; do not implement it until resolved against the cited technical reference. Source note: log_prob formulation. Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `SplineFlowHead.log_prob` according to its recorded sequence: 1 Pass theta forward through coupling layers f_1 .. f_L.
    2 Accumulate log determinants of the Jacobian.
    3 Evaluate base Gaussian log likelihood log p_0(z).
    4 Return log p_0(z) + sum(log_det). Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig.spline_coupling_layers=8, HaloConfig.spline_bins=8, HaloConfig.spline_tail_bound=5.0 Tests named by the stub: tests/halo/test_benchmarks.py. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `SplineFlowHead.log_prob` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M2 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**Coding guide — `SplineFlowHead.sample` (source line 123; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: The source stub explicitly flags this formulation for specification lookup; do not implement it until resolved against the cited technical reference. Source note: sample formulation. Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `SplineFlowHead.sample` according to its recorded sequence: 1 Sample base Gaussian noise z ~ N(0, I) of shape (B, n_samples, d_theta).
    2 Pass backward through inverse coupling layers f_L^{-1} .. f_1^{-1} conditioned on e_z.
    3 Return sampled parameters. Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig.n_posterior_draws=256 Tests named by the stub: tests/halo/test_benchmarks.py. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `SplineFlowHead.sample` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M2 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**Coding guide — `SplineFlowHead.loss` (source line 153; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: L_NLL = -mean(log q_phi(theta | e_z)) Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `SplineFlowHead.loss` according to its recorded sequence: 1 Validate inputs.
    2 Execute forward transformation.
    3 Return result. Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig Tests named by the stub: tests/halo/test_benchmarks.py. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `SplineFlowHead.loss` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M2 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**Implemented helper `FlowMatchingHead.__init__`.** This callable is not flagged as a `NotImplementedError` stub by the AST check. Its exact current signature is in the table; preserve its behavior and add a focused regression test before any change. This status is a source inspection result, not scientific validation.


**Coding guide — `FlowMatchingHead.log_prob` (source line 199; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: log q(theta | e_z) = log p_0(x_0) - int_0^1 Tr(dv_t / dx) dt Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `FlowMatchingHead.log_prob` according to its recorded sequence: 1 Integrate ODE backwards from t=1 to t=0 using Hutchinson trace estimator.
    2 Evaluate base density p_0(x_0).
    3 Return base density minus integrated divergence. Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig.fm_ode_steps=50 Tests named by the stub: tests/halo/test_benchmarks.py. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `FlowMatchingHead.log_prob` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M2 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**Coding guide — `FlowMatchingHead.sample` (source line 230; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: The source stub explicitly flags this formulation for specification lookup; do not implement it until resolved against the cited technical reference. Source note: sample formulation. Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `FlowMatchingHead.sample` according to its recorded sequence: 1 Sample base Gaussian noise x_0 ~ N(0, I).
    2 Integrate forward ODE dx/dt = v_t(x, t, e_z) from t=0 to t=1 over 50 steps.
    3 Return terminal states x_1. Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig.fm_ode_steps=50, HaloConfig.n_posterior_draws=256 Tests named by the stub: tests/halo/test_benchmarks.py. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `FlowMatchingHead.sample` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M2 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**Coding guide — `FlowMatchingHead.loss` (source line 260; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: L_FM = mean || v_t(x_t, t, e_z) - (x_1 - (1 - sigma_min)*x_0) ||^2 Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `FlowMatchingHead.loss` according to its recorded sequence: 1 Validate inputs.
    2 Execute forward transformation.
    3 Return result. Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig Tests named by the stub: tests/halo/test_benchmarks.py. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `FlowMatchingHead.loss` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M2 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**File-level definition of done.** All functions meet their individual gates; public module contracts have integration tests; parameter and model artifacts record versions and hashes; seeded runs are reproducible; failures are visible to callers; and scientific validation is reported separately from unit-test status.

## 20.2 farm_twin/halo/hierarchy.py — M3

Connects global hyperparameter distributions with local plot-level parameter distributions and partial pooling. Hierarchy is a statistical assumption about exchangeability, not just a neural-network layer.

For hierarchy.py, the AST record is authoritative for public names, annotations, defaults, and return types. Its docstrings supply algorithms where specified. This source-aware treatment intentionally distinguishes documented details from unresolved contracts: if an input shape, physical unit, configuration field, or validation threshold is omitted, it is not inferred from the name. Confirm that detail from the relevant specification and add it to the interface and tests before implementation.

| Function or method | Exact extracted signature | Stub status | Contract summary | Source line |
|---|---|---|---|---:|

| `GlobalHead.__init__` | `GlobalHead.__init__(self: None, e_farm_dim: int = 256, d_eta: int = 16) -> None` | implemented helper | Contract summary not recorded in this callable's docstring. | 47 |

| `GlobalHead.log_prob` | `GlobalHead.log_prob(self: None, eta: Any, e_farm: Any) -> Any` | stub | Contract summary not recorded in this callable's docstring. | 51 |

| `GlobalHead.sample` | `GlobalHead.sample(self: None, e_farm: Any, n_samples: int = 256) -> Any` | stub | Contract summary not recorded in this callable's docstring. | 80 |

| `hierarchical_pooling` | `hierarchical_pooling(zone_embeddings: Any, hierarchy_map: dict[str, Any]) -> tuple[Any, Any]` | stub | Contract summary not recorded in this callable's docstring. | 110 |

| `compute_multilevel_loss` | `compute_multilevel_loss(loss_zone: Any, loss_farm: Any, loss_global: Any, lambda_h: float = 0.5) -> Any` | stub | Contract summary not recorded in this callable's docstring. | 147 |

| `compute_partial_pooling_shrinkage` | `compute_partial_pooling_shrinkage(theta_zone: NDArray[Any], theta_plot: NDArray[Any], theta_farm: NDArray[Any], n_seasons: int) -> float` | stub | Contract summary not recorded in this callable's docstring. | 184 |


**Implemented helper `GlobalHead.__init__`.** This callable is not flagged as a `NotImplementedError` stub by the AST check. Its exact current signature is in the table; preserve its behavior and add a focused regression test before any change. This status is a source inspection result, not scientific validation.


**Coding guide — `GlobalHead.log_prob` (source line 51; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: The source stub explicitly flags this formulation for specification lookup; do not implement it until resolved against the cited technical reference. Source note: log_prob formulation. Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `GlobalHead.log_prob` according to its recorded sequence: 1 Validate inputs.
    2 Execute forward transformation.
    3 Return result. Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig Tests named by the stub: tests/halo/test_benchmarks.py. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `GlobalHead.log_prob` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M3 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**Coding guide — `GlobalHead.sample` (source line 80; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: The source stub explicitly flags this formulation for specification lookup; do not implement it until resolved against the cited technical reference. Source note: sample formulation. Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `GlobalHead.sample` according to its recorded sequence: 1 Validate inputs.
    2 Execute forward transformation.
    3 Return result. Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig Tests named by the stub: tests/halo/test_benchmarks.py. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `GlobalHead.sample` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M3 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**Coding guide — `hierarchical_pooling` (source line 110; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: e_plot_j = Mean_{z in plot_j}(MLP(e_z))
    e_farm_i = Mean_{p in farm_i}(MLP(e_p)) Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `hierarchical_pooling` according to its recorded sequence: 1 Group zone embeddings by plot and compute mean pooled representation.
    2 Group plot embeddings by farm and compute mean pooled representation.
    3 Return (plot_embeddings, farm_embeddings). Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig.e_z_dim=256 Tests named by the stub: tests/halo/test_benchmarks.py::test_hierarchical_pooling. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `hierarchical_pooling` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M3 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**Coding guide — `compute_multilevel_loss` (source line 147; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: E5.7: L_multi = L_zone(theta_z; e_z) + lambda_h * L_farm(theta_f; e_farm) + lambda_h * L_global(eta; e_farm) Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `compute_multilevel_loss` according to its recorded sequence: 1 Scale farm and global losses by lambda_h.
    2 Sum losses into total objective.
    3 Return scalar tensor. Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: None. Tests named by the stub: tests/halo/test_benchmarks.py::test_multilevel_loss_computation. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `compute_multilevel_loss` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M3 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**Coding guide — `compute_partial_pooling_shrinkage` (source line 184; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: S(n) = sigma_pop^2 / (sigma_pop^2 + sigma_obs^2 / n) Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `compute_partial_pooling_shrinkage` according to its recorded sequence: 1 Compute sample variance between zones and farm mean.
    2 Compute empirical shrinkage ratio.
    3 Return float value. Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: None. Tests named by the stub: tests/halo/test_benchmarks.py::test_shrinkage_diagnostics. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `compute_partial_pooling_shrinkage` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M3 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**File-level definition of done.** All functions meet their individual gates; public module contracts have integration tests; parameter and model artifacts record versions and hashes; seeded runs are reproducible; failures are visible to callers; and scientific validation is reported separately from unit-test status.

## 20.2 farm_twin/halo/infer.py — M7

Assembles online posterior inference from registered artifacts, current evidence, context, and the selected backend. It must reject unsupported inputs and return provenance-rich results rather than produce unsupported point advice.

For infer.py, the AST record is authoritative for public names, annotations, defaults, and return types. Its docstrings supply algorithms where specified. This source-aware treatment intentionally distinguishes documented details from unresolved contracts: if an input shape, physical unit, configuration field, or validation threshold is omitted, it is not inferred from the name. Confirm that detail from the relevant specification and add it to the interface and tests before implementation.

| Function or method | Exact extracted signature | Stub status | Contract summary | Source line |
|---|---|---|---|---:|

| `run_inference` | `run_inference(obs_set: ObservationSet, context: dict[str, float], weather: Any, model: Any, config: HaloConfig) -> PosteriorResult` | stub | Contract summary not recorded in this callable's docstring. | 37 |

| `assemble_posterior_result` | `assemble_posterior_result(draws: NDArray[Any], log_prob: float, typicality: float, meta: CalibrationMeta) -> PosteriorResult` | stub | Contract summary not recorded in this callable's docstring. | 98 |


**Coding guide — `run_inference` (source line 37; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: Algorithm 2 (Appendix B):
    1. U, mask = tokenize_observation_set(obs_set)
    2. e_z = SetEncoder(U, mask, c_z, w)
    3. theta_draws ~ q_phi(theta | e_z), M=256
    4. is_typical, score = TypicalityGate.evaluate(obs_set)
    5. If not typical: widen intervals or alert operator
    6. Apply conformal expansion q_hat
    7. Assemble PosteriorResult(status='CANDIDATE') Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `run_inference` according to its recorded sequence: 1 Convert obs_set to padded tokens and pad_mask using tokenize_observation_set.
    2 Encode static context via build_context_vector.
    3 Forward pass through SetEncoder to compute e_z.
    4 Draw M=256 samples from PosteriorHead.sample(e_z).
    5 Transform unconstrained draws back to bounded physical parameters.
    6 Check typicality gate; if flagged, widen posterior dispersion.
    7 Apply conformal bounds from pre-calibrated ConformalWrapper.
    8 Package and return PosteriorResult with status='CANDIDATE'. Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig.n_posterior_draws=256, HaloConfig.max_inference_latency_ms=10.0 Tests named by the stub: tests/halo/test_benchmarks.py::test_runtime_inference_latency. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `run_inference` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M7 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**Coding guide — `assemble_posterior_result` (source line 98; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: The source stub explicitly flags this formulation for specification lookup; do not implement it until resolved against the cited technical reference. Source note: assemble_posterior_result formulation. Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `assemble_posterior_result` according to its recorded sequence: 1 For each parameter column in draws, compute mean, std, 5th, and 95th percentiles.
    2 Format marginal_summaries dictionary.
    3 Instantiate PosteriorResult(status='CANDIDATE'). Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig Tests named by the stub: tests/halo/test_benchmarks.py. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `assemble_posterior_result` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M7 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**File-level definition of done.** All functions meet their individual gates; public module contracts have integration tests; parameter and model artifacts record versions and hashes; seeded runs are reproducible; failures are visible to callers; and scientific validation is reported separately from unit-test status.

## 20.2 farm_twin/halo/interfaces.py — M0

Defines protocol seams between HALO and the existing simulator, observation store, emulator, and promotion gate. These interfaces let the inference implementation depend on contracts rather than concrete infrastructure while preserving the authority of existing tested services.

For interfaces.py, the AST record is authoritative for public names, annotations, defaults, and return types. Its docstrings supply algorithms where specified. This source-aware treatment intentionally distinguishes documented details from unresolved contracts: if an input shape, physical unit, configuration field, or validation threshold is omitted, it is not inferred from the name. Confirm that detail from the relevant specification and add it to the interface and tests before implementation.

| Function or method | Exact extracted signature | Stub status | Contract summary | Source line |
|---|---|---|---|---:|

| `SimulatorProtocol.run` | `SimulatorProtocol.run(self: None, theta: dict[str, float], context: dict[str, Any], weather: Any) -> Any` | implemented helper | Contract summary not recorded in this callable's docstring. | 44 |

| `EmulatorProtocol.predict` | `EmulatorProtocol.predict(self: None, x: Any) -> tuple[Any, Any]` | implemented helper | Contract summary not recorded in this callable's docstring. | 67 |

| `EmulatorProtocol.in_range` | `EmulatorProtocol.in_range(self: None, x: Any) -> bool` | implemented helper | Contract summary not recorded in this callable's docstring. | 81 |

| `ObservationStoreProtocol.get_zone_observations` | `ObservationStoreProtocol.get_zone_observations(self: None, zone_id: str, season: str) -> ObservationSet` | implemented helper | Contract summary not recorded in this callable's docstring. | 97 |

| `ParameterSetRegistryProtocol.write_candidate` | `ParameterSetRegistryProtocol.write_candidate(self: None, result: PosteriorResult) -> str` | implemented helper | Contract summary not recorded in this callable's docstring. | 118 |

| `PromotionGateProtocol.evaluate` | `PromotionGateProtocol.evaluate(self: None, candidate_id: str, baseline_ladder: list[str]) -> dict[str, Any]` | implemented helper | Contract summary not recorded in this callable's docstring. | 134 |

| `PlannerUtilityProtocol.utility` | `PlannerUtilityProtocol.utility(self: None, action: dict[str, Any], theta: dict[str, float]) -> float` | implemented helper | Contract summary not recorded in this callable's docstring. | 156 |

| `MeasurementRanker.rank` | `MeasurementRanker.rank(self: None, candidates: list[MeasurementCandidate], posterior: PosteriorResult) -> list[RankedMeasurement]` | implemented helper | Contract summary not recorded in this callable's docstring. | 177 |

| `CalibrationBackend.fit` | `CalibrationBackend.fit(self: None, obs_sets: list[ObservationSet], priors: dict[str, Any], hierarchy: dict[str, Any]) -> PosteriorResult` | implemented helper | Contract summary not recorded in this callable's docstring. | 198 |


**Implemented helper `SimulatorProtocol.run`.** This callable is not flagged as a `NotImplementedError` stub by the AST check. Its exact current signature is in the table; preserve its behavior and add a focused regression test before any change. This status is a source inspection result, not scientific validation.


**Implemented helper `EmulatorProtocol.predict`.** This callable is not flagged as a `NotImplementedError` stub by the AST check. Its exact current signature is in the table; preserve its behavior and add a focused regression test before any change. This status is a source inspection result, not scientific validation.


**Implemented helper `EmulatorProtocol.in_range`.** This callable is not flagged as a `NotImplementedError` stub by the AST check. Its exact current signature is in the table; preserve its behavior and add a focused regression test before any change. This status is a source inspection result, not scientific validation.


**Implemented helper `ObservationStoreProtocol.get_zone_observations`.** This callable is not flagged as a `NotImplementedError` stub by the AST check. Its exact current signature is in the table; preserve its behavior and add a focused regression test before any change. This status is a source inspection result, not scientific validation.


**Implemented helper `ParameterSetRegistryProtocol.write_candidate`.** This callable is not flagged as a `NotImplementedError` stub by the AST check. Its exact current signature is in the table; preserve its behavior and add a focused regression test before any change. This status is a source inspection result, not scientific validation.


**Implemented helper `PromotionGateProtocol.evaluate`.** This callable is not flagged as a `NotImplementedError` stub by the AST check. Its exact current signature is in the table; preserve its behavior and add a focused regression test before any change. This status is a source inspection result, not scientific validation.


**Implemented helper `PlannerUtilityProtocol.utility`.** This callable is not flagged as a `NotImplementedError` stub by the AST check. Its exact current signature is in the table; preserve its behavior and add a focused regression test before any change. This status is a source inspection result, not scientific validation.


**Implemented helper `MeasurementRanker.rank`.** This callable is not flagged as a `NotImplementedError` stub by the AST check. Its exact current signature is in the table; preserve its behavior and add a focused regression test before any change. This status is a source inspection result, not scientific validation.


**Implemented helper `CalibrationBackend.fit`.** This callable is not flagged as a `NotImplementedError` stub by the AST check. Its exact current signature is in the table; preserve its behavior and add a focused regression test before any change. This status is a source inspection result, not scientific validation.


**File-level definition of done.** All functions meet their individual gates; public module contracts have integration tests; parameter and model artifacts record versions and hashes; seeded runs are reproducible; failures are visible to callers; and scientific validation is reported separately from unit-test status.

## 20.2 farm_twin/halo/obs_process.py — M0

Defines the observation schedule and the measurement process that turns latent simulator output into sparse, noisy evidence. This layer is essential because inference must condition on the process that generated observations, not on idealized latent states.

For obs_process.py, the AST record is authoritative for public names, annotations, defaults, and return types. Its docstrings supply algorithms where specified. This source-aware treatment intentionally distinguishes documented details from unresolved contracts: if an input shape, physical unit, configuration field, or validation threshold is omitted, it is not inferred from the name. Confirm that detail from the relevant specification and add it to the interface and tests before implementation.

| Function or method | Exact extracted signature | Stub status | Contract summary | Source line |
|---|---|---|---|---:|

| `sample_observation_schedule` | `sample_observation_schedule(rng: np.random.Generator, season_length_days: int = 150, k_min: int = 1, k_max: int = 10) -> list[tuple[Modality, float]]` | stub | Contract summary not recorded in this callable's docstring. | 38 |

| `simulate_observation_noise` | `simulate_observation_noise(modality: Modality, true_value: float, rng: np.random.Generator, plot_area_m2: float = 74.32) -> tuple[float, float]` | stub | Contract summary not recorded in this callable's docstring. | 82 |

| `simulate_observation_set` | `simulate_observation_set(true_trajectory: dict[str, Any], zone_id: str, season: str, rng: np.random.Generator, plot_area_m2: float = 74.32) -> ObservationSet` | stub | Contract summary not recorded in this callable's docstring. | 131 |


**Coding guide — `sample_observation_schedule` (source line 38; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: K ~ Uniform({1, ..., 10})
    t_i ~ Uniform(0, T_season) Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `sample_observation_schedule` according to its recorded sequence: 1 Draw total observation count K uniformly between k_min and k_max.
    2 For each observation, sample modality according to realistic field frequencies:
      (SAT_COVER: 40%, SOIL_MOISTURE: 25%, CANOPY_PHOTO: 20%, PHENOLOGY_DATE: 10%, YIELD: 5%).
    3 Sample inspection day t_days for each observation.
    4 Sort schedule chronologically. Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig.min_keep_tokens=1 Tests named by the stub: tests/halo/test_benchmarks.py::test_observation_schedule_sampling. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `sample_observation_schedule` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M0 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**Coding guide — `simulate_observation_noise` (source line 82; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: CANOPY_PHOTO: sigma ~ U(0.03, 0.10), bias ~ N(0, 0.03^2), y = clip(y_true + bias + eps, 0, 1)
    YIELD: sigma ~ U(0.04, 0.15), y = y_true * exp(eps - 0.5*sigma^2), eps ~ N(0, sigma^2)
    SOIL_MOISTURE: sigma ~ U(0.01, 0.04), y = clip(y_true + eps, 0, theta_s)
    PHENOLOGY_DATE: error ~ U(0, 5) days, sigma = 2.5 days
    SAT_COVER: sigma_sat = sigma_base * (1 + max(0, (100 - plot_area_m2)/100)) Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `simulate_observation_noise` according to its recorded sequence: 1 Check modality and select noise parameters per Section 5.1.
    2 For CANOPY_PHOTO, draw camera bias and normal noise; clamp to [0, 1].
    3 For YIELD, draw log-normal multiplicative error.
    4 For SOIL_MOISTURE, draw additive Gaussian noise.
    5 For PHENOLOGY_DATE, add integer day jitter.
    6 For SAT_COVER, inflate sigma if plot_area_m2 < 100 m2 (PlotPure policy).
    7 Return (noisy_value, sigma). Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig.discrepancy_sensor_bias_sigma=0.03 Tests named by the stub: tests/halo/test_benchmarks.py::test_observation_noise_models. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `simulate_observation_noise` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M0 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**Coding guide — `simulate_observation_set` (source line 131; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: y_ik = y_sim(t_ik) + eta_ik Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `simulate_observation_set` according to its recorded sequence: 1 Call sample_observation_schedule to obtain modality and time pairs.
    2 For each pair, interpolate true value from true_trajectory at t_days.
    3 Corrupt true value via simulate_observation_noise.
    4 Package into ObservationTuple with provenance='ESTIMATED'.
    5 Construct and return ObservationSet. Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig.min_keep_tokens=1 Tests named by the stub: tests/halo/test_benchmarks.py::test_observation_set_generation. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `simulate_observation_set` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M0 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**File-level definition of done.** All functions meet their individual gates; public module contracts have integration tests; parameter and model artifacts record versions and hashes; seeded runs are reproducible; failures are visible to callers; and scientific validation is reported separately from unit-test status.

## 20.2 farm_twin/halo/plotpure/baseline_naive.py — M6

Provides transparent naive baselines and a figure-reproduction check against the cited source protocol. A baseline is valuable precisely because it makes the contribution of a more complex method measurable.

For plotpure/baseline_naive.py, the AST record is authoritative for public names, annotations, defaults, and return types. Its docstrings supply algorithms where specified. This source-aware treatment intentionally distinguishes documented details from unresolved contracts: if an input shape, physical unit, configuration field, or validation threshold is omitted, it is not inferred from the name. Confirm that detail from the relevant specification and add it to the interface and tests before implementation.

| Function or method | Exact extracted signature | Stub status | Contract summary | Source line |
|---|---|---|---|---:|

| `compute_naive_fcover` | `compute_naive_fcover(pixel_refl_red: float, pixel_refl_nir: float) -> float` | stub | Contract summary not recorded in this callable's docstring. | 28 |

| `verify_figure_1_check` | `verify_figure_1_check(plot_fill_fraction: float = 0.74) -> dict[str, float]` | stub | Contract summary not recorded in this callable's docstring. | 63 |


**Coding guide — `compute_naive_fcover` (source line 28; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: NDVI = (NIR - Red) / (NIR + Red)
    fCover_naive = clip((NDVI - NDVI_soil) / (NDVI_veg - NDVI_soil), 0, 1) Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `compute_naive_fcover` according to its recorded sequence: 1 Validate inputs.
        2 Execute forward transformation.
        3 Return result. Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig Tests named by the stub: tests/halo/test_benchmarks.py::test_naive_baseline_figure_1. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `compute_naive_fcover` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M6 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**Coding guide — `verify_figure_1_check` (source line 63; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: The source stub explicitly flags this formulation for specification lookup; do not implement it until resolved against the cited technical reference. Source note: verify_figure_1_check formulation. Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `verify_figure_1_check` according to its recorded sequence: 1 Validate inputs.
        2 Execute forward transformation.
        3 Return result. Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig Tests named by the stub: tests/halo/test_benchmarks.py. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `verify_figure_1_check` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M6 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**File-level definition of done.** All functions meet their individual gates; public module contracts have integration tests; parameter and model artifacts record versions and hashes; seeded runs are reproducible; failures are visible to callers; and scientific validation is reported separately from unit-test status.

## 20.2 farm_twin/halo/plotpure/geometry.py — M6

Maps plot geometry to pixel footprints and point-spread weights. Geometry and coordinate reference systems must be explicit because a small plot can occupy only a fraction of a satellite pixel.

For plotpure/geometry.py, the AST record is authoritative for public names, annotations, defaults, and return types. Its docstrings supply algorithms where specified. This source-aware treatment intentionally distinguishes documented details from unresolved contracts: if an input shape, physical unit, configuration field, or validation threshold is omitted, it is not inferred from the name. Confirm that detail from the relevant specification and add it to the interface and tests before implementation.

| Function or method | Exact extracted signature | Stub status | Contract summary | Source line |
|---|---|---|---|---:|

| `gaussian_psf_kernel` | `gaussian_psf_kernel(grid_size: int = 5, sigma: float = 0.5) -> NDArray[Any]` | stub | Contract summary not recorded in this callable's docstring. | 32 |

| `rasterize_plot_mask` | `rasterize_plot_mask(plot_polygon: Any, pixel_bounds: tuple[float, float, float, float], sub_res: float = 1.0) -> NDArray[Any]` | stub | Contract summary not recorded in this callable's docstring. | 67 |

| `compute_pixel_overlap_weights` | `compute_pixel_overlap_weights(plot_polygon: Any, pixel_coords: list[tuple[float, float]], psf_sigma: float = 0.5, jitter: tuple[float, float] = (0.0, 0.0)) -> NDArray[Any]` | stub | Contract summary not recorded in this callable's docstring. | 104 |


**Coding guide — `gaussian_psf_kernel` (source line 32; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: k(x, y) = (1 / (2*pi*sigma^2)) * exp(-(x^2 + y^2) / (2*sigma^2)) Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `gaussian_psf_kernel` according to its recorded sequence: 1 Validate inputs.
        2 Execute forward transformation.
        3 Return result. Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig Tests named by the stub: tests/halo/test_benchmarks.py::test_psf_kernel_properties. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `gaussian_psf_kernel` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M6 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**Coding guide — `rasterize_plot_mask` (source line 67; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: The source stub explicitly flags this formulation for specification lookup; do not implement it until resolved against the cited technical reference. Source note: rasterize_plot_mask formulation. Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `rasterize_plot_mask` according to its recorded sequence: 1 Validate inputs.
        2 Execute forward transformation.
        3 Return result. Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig Tests named by the stub: tests/halo/test_benchmarks.py. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `rasterize_plot_mask` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M6 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**Coding guide — `compute_pixel_overlap_weights` (source line 104; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: E5.13: a_ij = int_{Pixel_i} (m_j(x - dx, y - dy) * k_sigma(x, y)) dx dy Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `compute_pixel_overlap_weights` according to its recorded sequence: 1 Shift plot polygon coordinates by registration jitter (dx, dy).
    2 For each Sentinel-2 10-m pixel:
    3 Compute intersection area between pixel and jittered polygon.
    4 Convolve intersection geometry with Gaussian PSF kernel k_sigma.
    5 Return normalized overlap weight vector a_ij. Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig Tests named by the stub: tests/halo/test_benchmarks.py::test_overlap_weights_geometry. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `compute_pixel_overlap_weights` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M6 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**File-level definition of done.** All functions meet their individual gates; public module contracts have integration tests; parameter and model artifacts record versions and hashes; seeded runs are reproducible; failures are visible to callers; and scientific validation is reported separately from unit-test status.

## 20.2 farm_twin/halo/plotpure/operator.py — M6

Combines geometric weights, spectral indices, and unmixing outputs into plot-level vegetation observations for downstream inference. Its pure-pixel and uncertainty behavior must remain explicit.

For plotpure/operator.py, the AST record is authoritative for public names, annotations, defaults, and return types. Its docstrings supply algorithms where specified. This source-aware treatment intentionally distinguishes documented details from unresolved contracts: if an input shape, physical unit, configuration field, or validation threshold is omitted, it is not inferred from the name. Confirm that detail from the relevant specification and add it to the interface and tests before implementation.

| Function or method | Exact extracted signature | Stub status | Contract summary | Source line |
|---|---|---|---|---:|

| `compute_vegetation_indices` | `compute_vegetation_indices(refl_dict: dict[str, float]) -> dict[str, float]` | stub | Contract summary not recorded in this callable's docstring. | 31 |

| `estimate_pure_plot_cover` | `estimate_pure_plot_cover(pixel_patch: NDArray[Any], plot_polygon: Any, unmixing_model: Any) -> tuple[float, float]` | stub | Contract summary not recorded in this callable's docstring. | 67 |


**Coding guide — `compute_vegetation_indices` (source line 31; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: The source stub explicitly flags this formulation for specification lookup; do not implement it until resolved against the cited technical reference. Source note: compute_vegetation_indices formulation. Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `compute_vegetation_indices` according to its recorded sequence: 1 Validate inputs.
        2 Execute forward transformation.
        3 Return result. Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig Tests named by the stub: tests/halo/test_benchmarks.py::test_vegetation_indices. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `compute_vegetation_indices` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M6 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**Coding guide — `estimate_pure_plot_cover` (source line 67; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: The source stub explicitly flags this formulation for specification lookup; do not implement it until resolved against the cited technical reference. Source note: estimate_pure_plot_cover formulation. Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `estimate_pure_plot_cover` according to its recorded sequence: 1 Compute geometric overlap weights a_ij convolved with PSF.
    2 Feed pixel patch and weights to unmixing_model.
    3 Compute fCover from predicted pure crop reflectance.
    4 Inflate sigma if plot area < 100 m2 per mixed-pixel policy.
    5 Return (pure_fcover, sigma). Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig Tests named by the stub: tests/halo/test_benchmarks.py. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `estimate_pure_plot_cover` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M6 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**File-level definition of done.** All functions meet their individual gates; public module contracts have integration tests; parameter and model artifacts record versions and hashes; seeded runs are reproducible; failures are visible to callers; and scientific validation is reported separately from unit-test status.

## 20.2 farm_twin/halo/plotpure/synth_mixtures.py — M6

Creates controlled mixed-pixel cases for testing unmixing behavior. Synthetic mixtures support unit and robustness tests but are not satellite observations or evidence of field accuracy.

For plotpure/synth_mixtures.py, the AST record is authoritative for public names, annotations, defaults, and return types. Its docstrings supply algorithms where specified. This source-aware treatment intentionally distinguishes documented details from unresolved contracts: if an input shape, physical unit, configuration field, or validation threshold is omitted, it is not inferred from the name. Confirm that detail from the relevant specification and add it to the interface and tests before implementation.

| Function or method | Exact extracted signature | Stub status | Contract summary | Source line |
|---|---|---|---|---:|

| `sample_random_plot_geometry` | `sample_random_plot_geometry(area_m2_range: tuple[float, float] = (55.0, 125.0), rng: np.random.Generator | None = None) -> Any` | stub | Contract summary not recorded in this callable's docstring. | 31 |

| `mix_spectral_pixels` | `mix_spectral_pixels(pure_crop_refl: NDArray[Any], bg_refl: NDArray[Any], a_ij: NDArray[Any], noise_sigma: float = 0.02) -> NDArray[Any]` | stub | Contract summary not recorded in this callable's docstring. | 67 |


**Coding guide — `sample_random_plot_geometry` (source line 31; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: The source stub explicitly flags this formulation for specification lookup; do not implement it until resolved against the cited technical reference. Source note: sample_random_plot_geometry formulation. Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `sample_random_plot_geometry` according to its recorded sequence: 1 Validate inputs.
        2 Execute forward transformation.
        3 Return result. Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig Tests named by the stub: tests/halo/test_benchmarks.py. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `sample_random_plot_geometry` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M6 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**Coding guide — `mix_spectral_pixels` (source line 67; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: y_i = a_ij * rho_crop + (1 - a_ij) * rho_bg + eps_i, eps_i ~ Normal(0, sigma^2) Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `mix_spectral_pixels` according to its recorded sequence: 1 Validate inputs.
        2 Execute forward transformation.
        3 Return result. Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig Tests named by the stub: tests/halo/test_benchmarks.py::test_spectral_mixing. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `mix_spectral_pixels` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M6 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**File-level definition of done.** All functions meet their individual gates; public module contracts have integration tests; parameter and model artifacts record versions and hashes; seeded runs are reproducible; failures are visible to callers; and scientific validation is reported separately from unit-test status.

## 20.2 farm_twin/halo/plotpure/temporal_prior.py — M6

Represents crop-cover trajectories over time with an encoder/decoder prior. Temporal smoothness and seasonal structure are assumptions that require separate validation against real sequences.

For plotpure/temporal_prior.py, the AST record is authoritative for public names, annotations, defaults, and return types. Its docstrings supply algorithms where specified. This source-aware treatment intentionally distinguishes documented details from unresolved contracts: if an input shape, physical unit, configuration field, or validation threshold is omitted, it is not inferred from the name. Confirm that detail from the relevant specification and add it to the interface and tests before implementation.

| Function or method | Exact extracted signature | Stub status | Contract summary | Source line |
|---|---|---|---|---:|

| `CropTrajectoryVAE.__init__` | `CropTrajectoryVAE.__init__(self: None, n_bands: int = 6, latent_dim: int = 16) -> None` | implemented helper | Contract summary not recorded in this callable's docstring. | 37 |

| `CropTrajectoryVAE.encode` | `CropTrajectoryVAE.encode(self: None, trajectory: Any) -> tuple[Any, Any]` | stub | Encode smooth temporal crop trajectory into latent Gaussian space. | 41 |

| `CropTrajectoryVAE.decode` | `CropTrajectoryVAE.decode(self: None, z: Any) -> Any` | stub | Decode latent vector into smooth temporal crop trajectory. | 70 |

| `sample_prior_trajectory` | `sample_prior_trajectory(crop_type: str, season_length_days: int = 150) -> NDArray[Any]` | stub | Contract summary not recorded in this callable's docstring. | 100 |


**Implemented helper `CropTrajectoryVAE.__init__`.** This callable is not flagged as a `NotImplementedError` stub by the AST check. Its exact current signature is in the table; preserve its behavior and add a focused regression test before any change. This status is a source inspection result, not scientific validation.


**Coding guide — `CropTrajectoryVAE.encode` (source line 41; Currently a NotImplementedError stub.).** Contract: Encode smooth temporal crop trajectory into latent Gaussian space. Equation: The source stub explicitly flags this formulation for specification lookup; do not implement it until resolved against the cited technical reference. Source note: encode formulation. Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `CropTrajectoryVAE.encode` according to its recorded sequence: 1 Validate inputs.
    2 Execute forward transformation.
    3 Return result. Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig Tests named by the stub: tests/halo/test_benchmarks.py. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `CropTrajectoryVAE.encode` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M6 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**Coding guide — `CropTrajectoryVAE.decode` (source line 70; Currently a NotImplementedError stub.).** Contract: Decode latent vector into smooth temporal crop trajectory. Equation: The source stub explicitly flags this formulation for specification lookup; do not implement it until resolved against the cited technical reference. Source note: decode formulation. Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `CropTrajectoryVAE.decode` according to its recorded sequence: 1 Validate inputs.
    2 Execute forward transformation.
    3 Return result. Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig Tests named by the stub: tests/halo/test_benchmarks.py. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `CropTrajectoryVAE.decode` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M6 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**Coding guide — `sample_prior_trajectory` (source line 100; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: The source stub explicitly flags this formulation for specification lookup; do not implement it until resolved against the cited technical reference. Source note: sample_prior_trajectory formulation. Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `sample_prior_trajectory` according to its recorded sequence: 1 Validate inputs.
        2 Execute forward transformation.
        3 Return result. Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig Tests named by the stub: tests/halo/test_benchmarks.py. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `sample_prior_trajectory` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M6 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**File-level definition of done.** All functions meet their individual gates; public module contracts have integration tests; parameter and model artifacts record versions and hashes; seeded runs are reproducible; failures are visible to callers; and scientific validation is reported separately from unit-test status.

## 20.2 farm_twin/halo/plotpure/unmixing.py — M6

Maps mixed spectral pixels into plot-level cover estimates and a training objective. It must retain uncertainty and account for spatial mixing, mixed backgrounds, and sub-pixel support.

For plotpure/unmixing.py, the AST record is authoritative for public names, annotations, defaults, and return types. Its docstrings supply algorithms where specified. This source-aware treatment intentionally distinguishes documented details from unresolved contracts: if an input shape, physical unit, configuration field, or validation threshold is omitted, it is not inferred from the name. Confirm that detail from the relevant specification and add it to the interface and tests before implementation.

| Function or method | Exact extracted signature | Stub status | Contract summary | Source line |
|---|---|---|---|---:|

| `PlotPureUnmixingNetwork.__init__` | `PlotPureUnmixingNetwork.__init__(self: None, n_pixels: int = 9, n_bands: int = 6, hidden_dim: int = 128) -> None` | implemented helper | Contract summary not recorded in this callable's docstring. | 35 |

| `PlotPureUnmixingNetwork.forward` | `PlotPureUnmixingNetwork.forward(self: None, y_pixels: Any, a_ij_weights: Any) -> tuple[Any, Any, Any]` | stub | Contract summary not recorded in this callable's docstring. | 40 |

| `compute_unmixing_loss` | `compute_unmixing_loss(y_obs: Any, a_ij: Any, rho_crop_pred: Any, rho_bg_pred: Any, lambda_phys: float = 0.1) -> Any` | stub | Contract summary not recorded in this callable's docstring. | 74 |


**Implemented helper `PlotPureUnmixingNetwork.__init__`.** This callable is not flagged as a `NotImplementedError` stub by the AST check. Its exact current signature is in the table; preserve its behavior and add a focused regression test before any change. This status is a source inspection result, not scientific validation.


**Coding guide — `PlotPureUnmixingNetwork.forward` (source line 40; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: The source stub explicitly flags this formulation for specification lookup; do not implement it until resolved against the cited technical reference. Source note: forward formulation. Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `PlotPureUnmixingNetwork.forward` according to its recorded sequence: 1 Validate inputs.
    2 Execute forward transformation.
    3 Return result. Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig Tests named by the stub: tests/halo/test_benchmarks.py. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `PlotPureUnmixingNetwork.forward` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M6 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**Coding guide — `compute_unmixing_loss` (source line 74; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation:  Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `compute_unmixing_loss` according to its recorded sequence: 1 Compute reconstructed pixel spectra: y_hat = a_ij * rho_crop + (1 - a_ij) * rho_bg.
    2 Compute reconstruction MSE: || y_obs - y_hat ||^2.
    3 Compute physical penalty: ReLU(rho_crop[B4] - rho_crop[B8]) (penalizing inverted NDVI).
    4 Sum reconstruction error and lambda_phys * penalty.
    5 Return scalar loss. Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig Tests named by the stub: tests/halo/test_benchmarks.py::test_unmixing_loss_computation. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `compute_unmixing_loss` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M6 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**File-level definition of done.** All functions meet their individual gates; public module contracts have integration tests; parameter and model artifacts record versions and hashes; seeded runs are reproducible; failures are visible to callers; and scientific validation is reported separately from unit-test status.

## 20.2 farm_twin/halo/poc_baseline.py — M1

Reproduces the compact proof-of-concept workflow and evaluates it across generated observation sets. Its role is a baseline for later milestones, not proof of field validity or a replacement for the main crop engine.

For poc_baseline.py, the AST record is authoritative for public names, annotations, defaults, and return types. Its docstrings supply algorithms where specified. This source-aware treatment intentionally distinguishes documented details from unresolved contracts: if an input shape, physical unit, configuration field, or validation threshold is omitted, it is not inferred from the name. Confirm that detail from the relevant specification and add it to the interface and tests before implementation.

| Function or method | Exact extracted signature | Stub status | Contract summary | Source line |
|---|---|---|---|---:|

| `run_poc_baseline` | `run_poc_baseline(data_path: str) -> dict[str, Any]` | stub | Contract summary not recorded in this callable's docstring. | 37 |

| `evaluate_observation_sets` | `evaluate_observation_sets(predictions: dict[str, Any], ground_truth: Any) -> dict[str, float]` | stub | Contract summary not recorded in this callable's docstring. | 73 |

| `calibrate_cqr_poc` | `calibrate_cqr_poc(residuals: NDArray[Any], calib_mask: NDArray[Any], alpha: float = 0.1) -> float` | stub | Contract summary not recorded in this callable's docstring. | 108 |


**Coding guide — `run_poc_baseline` (source line 37; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: Quantile pinball loss: L_q(y, y_hat) = max(q(y - y_hat), (q - 1)(y - y_hat)) Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `run_poc_baseline` according to its recorded sequence: 1 Load synthetic observations and true parameters.
    2 Split data: train on seasons <= 1994, hold out 1992-1994 for CQR, test on 1995-2000.
    3 Train three LightGBM models per parameter (alpha=0.05, 0.50, 0.95).
    4 Predict intervals on test set.
    5 Return predictions dictionary. Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig Tests named by the stub: tests/halo/test_benchmarks.py::test_poc_baseline_run. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `run_poc_baseline` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M1 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**Coding guide — `evaluate_observation_sets` (source line 73; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: Eq. F1: Info = sum_{j=1}^d -0.5 * ln(1 - R_j^2) Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `evaluate_observation_sets` according to its recorded sequence: 1 For each observation subset (e.g. 'End-of-season yield only', '3 satellite visits', etc.):
    2 Compute coefficient of determination R_j^2 per parameter.
    3 Compute Info metric summing -0.5 * ln(1 - R^2).
    4 Return dictionary. Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig Tests named by the stub: tests/halo/test_benchmarks.py::test_information_metric. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `evaluate_observation_sets` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M1 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**Coding guide — `calibrate_cqr_poc` (source line 108; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: The source stub explicitly flags this formulation for specification lookup; do not implement it until resolved against the cited technical reference. Source note: calibrate_cqr_poc formulation. Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `calibrate_cqr_poc` according to its recorded sequence: 1 Validate inputs.
        2 Execute forward transformation.
        3 Return result. Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig Tests named by the stub: tests/halo/test_benchmarks.py. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `calibrate_cqr_poc` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M1 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**File-level definition of done.** All functions meet their individual gates; public module contracts have integration tests; parameter and model artifacts record versions and hashes; seeded runs are reproducible; failures are visible to callers; and scientific validation is reported separately from unit-test status.

## 20.2 farm_twin/halo/prior.py — M0

Owns parameter support, transformations, hierarchical prior draws, and deterministic prior hashing. The module sits before simulation and determines what scientific worlds the simulator is asked to represent.

For prior.py, the AST record is authoritative for public names, annotations, defaults, and return types. Its docstrings supply algorithms where specified. This source-aware treatment intentionally distinguishes documented details from unresolved contracts: if an input shape, physical unit, configuration field, or validation threshold is omitted, it is not inferred from the name. Confirm that detail from the relevant specification and add it to the interface and tests before implementation.

| Function or method | Exact extracted signature | Stub status | Contract summary | Source line |
|---|---|---|---|---:|

| `transform_to_unconstrained` | `transform_to_unconstrained(theta: dict[str, float], specs: list[ParameterSpec]) -> dict[str, float]` | stub | Contract summary not recorded in this callable's docstring. | 43 |

| `transform_to_constrained` | `transform_to_constrained(theta_unconstrained: dict[str, float], specs: list[ParameterSpec]) -> dict[str, float]` | stub | Contract summary not recorded in this callable's docstring. | 82 |

| `sample_hyperprior` | `sample_hyperprior(rng: np.random.Generator, n_samples: int = 1) -> dict[str, NDArray[Any]]` | stub | Contract summary not recorded in this callable's docstring. | 119 |

| `sample_hierarchy` | `sample_hierarchy(eta: dict[str, NDArray[Any]], hierarchy_tree: dict[str, Any], rng: np.random.Generator) -> dict[str, dict[str, float]]` | stub | Contract summary not recorded in this callable's docstring. | 155 |

| `compute_prior_hash` | `compute_prior_hash(specs: list[ParameterSpec], hyper_config: dict[str, Any]) -> str` | stub | Contract summary not recorded in this callable's docstring. | 199 |


**Coding guide — `transform_to_unconstrained` (source line 43; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: Logit: x = logit((theta - lower) / (upper - lower)) = ln(u / (1 - u))
    Log: x = ln(theta - lower)
    Identity: x = theta Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `transform_to_unconstrained` according to its recorded sequence: 1 Iterate over specs.
    2 Normalize theta[name] into (0, 1) using bounds.
    3 Apply specified bijection (logit/log).
    4 Guard against exact boundary saturation (+-1e-7 epsilon). Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: None (uses ParameterSpec.bounds and transform). Tests named by the stub: tests/halo/test_benchmarks.py::test_prior_invertibility. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `transform_to_unconstrained` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M0 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**Coding guide — `transform_to_constrained` (source line 82; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: Sigmoid: u = 1 / (1 + exp(-x))
    Physical: theta = lower + (upper - lower) * u Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `transform_to_constrained` according to its recorded sequence: 1 Iterate over specs.
    2 Apply inverse bijection (sigmoid or exp).
    3 Rescale to [lower, upper] domain. Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: None. Tests named by the stub: tests/halo/test_benchmarks.py::test_prior_invertibility. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `transform_to_constrained` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M0 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**Coding guide — `sample_hyperprior` (source line 119; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: E2.1: mu_k ~ Normal(mu_0, sigma_0^2), tau_k ~ HalfNormal(s_0) Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `sample_hyperprior` according to its recorded sequence: 1 Sample mu_k from broad normal distribution centered at literature default.
    2 Sample tau_k from half-normal scale distribution.
    3 Package into dictionary per parameter. Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig.e_z_dim Tests named by the stub: tests/halo/test_benchmarks.py::test_hyperprior_sampling. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `sample_hyperprior` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M0 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**Coding guide — `sample_hierarchy` (source line 155; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation:  Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `sample_hierarchy` according to its recorded sequence: 1 Draw farm-level center from regional hyperprior.
    2 For each plot in farm, draw plot perturbation.
    3 For each zone in plot, draw zone perturbation (e.g. yield-gap multiplier).
    4 Transform all draws to constrained physical domain. Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: None. Tests named by the stub: tests/halo/test_benchmarks.py::test_hierarchical_shrinkage. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `sample_hierarchy` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M0 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**Coding guide — `compute_prior_hash` (source line 199; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: H_prior = SHA256(JSON(canonical_specs)) Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `compute_prior_hash` according to its recorded sequence: 1 Sort specs alphabetically by parameter name.
    2 Serialize names, kinds, bounds, and transforms into canonical JSON string.
    3 Compute and return SHA-256 digest. Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: None. Tests named by the stub: tests/halo/test_types.py::test_calibration_meta_hashes. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `compute_prior_hash` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M0 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**File-level definition of done.** All functions meet their individual gates; public module contracts have integration tests; parameter and model artifacts record versions and hashes; seeded runs are reproducible; failures are visible to callers; and scientific validation is reported separately from unit-test status.

## 20.2 farm_twin/halo/registry.py — M7

Packages model artifacts and transfers candidates to the existing promotion gate. Packaging is not promotion: approval depends on independent evaluation and recorded evidence.

For registry.py, the AST record is authoritative for public names, annotations, defaults, and return types. Its docstrings supply algorithms where specified. This source-aware treatment intentionally distinguishes documented details from unresolved contracts: if an input shape, physical unit, configuration field, or validation threshold is omitted, it is not inferred from the name. Confirm that detail from the relevant specification and add it to the interface and tests before implementation.

| Function or method | Exact extracted signature | Stub status | Contract summary | Source line |
|---|---|---|---|---:|

| `package_halo_artifact` | `package_halo_artifact(weights_path: str, config: HaloConfig, diagnostics: dict[str, Any], git_commit: str) -> dict[str, Any]` | stub | Contract summary not recorded in this callable's docstring. | 35 |

| `handoff_to_promotion_gate` | `handoff_to_promotion_gate(artifact: dict[str, Any], gate_service: Any) -> dict[str, Any]` | stub | Contract summary not recorded in this callable's docstring. | 76 |


**Coding guide — `package_halo_artifact` (source line 35; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: The source stub explicitly flags this formulation for specification lookup; do not implement it until resolved against the cited technical reference. Source note: package_halo_artifact formulation. Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `package_halo_artifact` according to its recorded sequence: 1 Compute SHA-256 checksum of weights file.
    2 Serialize HaloConfig to JSON.
    3 Build CalibrationMeta structure.
    4 Assemble manifest with status='CANDIDATE'.
    5 Return manifest dictionary. Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig Tests named by the stub: tests/halo/test_types.py::test_model_packaging. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `package_halo_artifact` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M7 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**Coding guide — `handoff_to_promotion_gate` (source line 76; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: The source stub explicitly flags this formulation for specification lookup; do not implement it until resolved against the cited technical reference. Source note: handoff_to_promotion_gate formulation. Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `handoff_to_promotion_gate` according to its recorded sequence: 1 Validate inputs.
        2 Execute forward transformation.
        3 Return result. Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig Tests named by the stub: tests/halo/test_benchmarks.py. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `handoff_to_promotion_gate` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M7 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**File-level definition of done.** All functions meet their individual gates; public module contracts have integration tests; parameter and model artifacts record versions and hashes; seeded runs are reproducible; failures are visible to callers; and scientific validation is reported separately from unit-test status.

## 20.2 farm_twin/halo/sim/aquacrop_wrapper.py — M0

Adapts the pinned crop simulator to HALO's batch-generation contracts. It must preserve reproducible inputs and explicit simulator identity and report failures rather than quietly substituting another crop engine.

For sim/aquacrop_wrapper.py, the AST record is authoritative for public names, annotations, defaults, and return types. Its docstrings supply algorithms where specified. This source-aware treatment intentionally distinguishes documented details from unresolved contracts: if an input shape, physical unit, configuration field, or validation threshold is omitted, it is not inferred from the name. Confirm that detail from the relevant specification and add it to the interface and tests before implementation.

| Function or method | Exact extracted signature | Stub status | Contract summary | Source line |
|---|---|---|---|---:|

| `run_aquacrop_season` | `run_aquacrop_season(theta: dict[str, float], weather_df: Any, soil_preset: str = 'SandyLoam', planting_date: str = '10/15') -> dict[str, Any]` | stub | Contract summary not recorded in this callable's docstring. | 35 |

| `run_aquacrop_batch` | `run_aquacrop_batch(theta_batch: list[dict[str, float]], context_batch: list[dict[str, Any]], weather_batch: list[Any], n_workers: int = 4) -> list[dict[str, Any]]` | stub | Contract summary not recorded in this callable's docstring. | 82 |

| `get_simulator_hash` | `get_simulator_hash() -> str` | implemented helper | Contract summary not recorded in this callable's docstring. | 121 |


**Coding guide — `run_aquacrop_season` (source line 35; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: The source stub explicitly flags this formulation for specification lookup; do not implement it until resolved against the cited technical reference. Source note: run_aquacrop_season formulation. Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `run_aquacrop_season` according to its recorded sequence: 1 Instantiate AquaCrop model with weather and soil preset.
    2 Apply theta parameter overrides (WP, CCx, Zmax).
    3 Run simulation deterministically across season.
    4 Extract daily time series arrays and final yield.
    5 Return trajectory dict. Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig Tests named by the stub: tests/halo/test_benchmarks.py::test_aquacrop_wrapper_execution. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `run_aquacrop_season` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M0 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**Coding guide — `run_aquacrop_batch` (source line 82; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: The source stub explicitly flags this formulation for specification lookup; do not implement it until resolved against the cited technical reference. Source note: run_aquacrop_batch formulation. Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `run_aquacrop_batch` according to its recorded sequence: 1 Use multiprocessing.Pool or concurrent.futures.ProcessPoolExecutor.
    2 Distribute simulations across worker processes.
    3 Collect results and preserve ordering.
    4 Return list of trajectories. Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig Tests named by the stub: tests/halo/test_benchmarks.py. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `run_aquacrop_batch` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M0 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**Implemented helper `get_simulator_hash`.** This callable is not flagged as a `NotImplementedError` stub by the AST check. Its exact current signature is in the table; preserve its behavior and add a focused regression test before any change. This status is a source inspection result, not scientific validation.


**File-level definition of done.** All functions meet their individual gates; public module contracts have integration tests; parameter and model artifacts record versions and hashes; seeded runs are reproducible; failures are visible to callers; and scientific validation is reported separately from unit-test status.

## 20.2 farm_twin/halo/sim/external_audit.py — M4

Provides subprocess or container boundaries for independently configured crop-model audits and parses their outputs. Restricted or unavailable software stays out of the in-process runtime and must be reported as unavailable.

For sim/external_audit.py, the AST record is authoritative for public names, annotations, defaults, and return types. Its docstrings supply algorithms where specified. This source-aware treatment intentionally distinguishes documented details from unresolved contracts: if an input shape, physical unit, configuration field, or validation threshold is omitted, it is not inferred from the name. Confirm that detail from the relevant specification and add it to the interface and tests before implementation.

| Function or method | Exact extracted signature | Stub status | Contract summary | Source line |
|---|---|---|---|---:|

| `run_wofost_subprocess` | `run_wofost_subprocess(crop_params: dict[str, float], weather_file: str, soil_file: str) -> dict[str, Any]` | stub | Contract summary not recorded in this callable's docstring. | 32 |

| `run_dssat_container` | `run_dssat_container(crop_params: dict[str, float], experiment_dir: str) -> dict[str, Any]` | stub | Contract summary not recorded in this callable's docstring. | 70 |

| `parse_external_simulation_output` | `parse_external_simulation_output(output_path: str, format_type: str = 'wofost') -> dict[str, Any]` | stub | Contract summary not recorded in this callable's docstring. | 106 |


**Coding guide — `run_wofost_subprocess` (source line 32; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: The source stub explicitly flags this formulation for specification lookup; do not implement it until resolved against the cited technical reference. Source note: run_wofost_subprocess formulation. Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `run_wofost_subprocess` according to its recorded sequence: 1 Serialize parameters to a temporary YAML/JSON configuration.
    2 Execute `python -m pcse_cli ...` as a distinct subprocess.
    3 Parse stdout / generated output CSV.
    4 Return trajectory dictionary. Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig Tests named by the stub: tests/halo/test_benchmarks.py::test_external_wofost_boundary. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `run_wofost_subprocess` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M4 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**Coding guide — `run_dssat_container` (source line 70; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: The source stub explicitly flags this formulation for specification lookup; do not implement it until resolved against the cited technical reference. Source note: run_dssat_container formulation. Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `run_dssat_container` according to its recorded sequence: 1 Write parameters into DSSAT experiment files.
    2 Run `docker run ... dssat-csm ...`.
    3 Read and parse PlantGro.OUT and Summary.OUT files.
    4 Return trajectory dict. Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig Tests named by the stub: tests/halo/test_benchmarks.py. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `run_dssat_container` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M4 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**Coding guide — `parse_external_simulation_output` (source line 106; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: The source stub explicitly flags this formulation for specification lookup; do not implement it until resolved against the cited technical reference. Source note: parse_external_simulation_output formulation. Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `parse_external_simulation_output` according to its recorded sequence: 1 Validate inputs.
        2 Execute forward transformation.
        3 Return result. Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig Tests named by the stub: tests/halo/test_benchmarks.py. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `parse_external_simulation_output` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M4 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**File-level definition of done.** All functions meet their individual gates; public module contracts have integration tests; parameter and model artifacts record versions and hashes; seeded runs are reproducible; failures are visible to callers; and scientific validation is reported separately from unit-test status.

## 20.2 farm_twin/halo/tokenizer.py — M2

Maps typed, asynchronous observations into model tokens and masks. It must preserve modality, uncertainty, time, and provenance semantics while making padding and intentionally dropped evidence explicit.

For tokenizer.py, the AST record is authoritative for public names, annotations, defaults, and return types. Its docstrings supply algorithms where specified. This source-aware treatment intentionally distinguishes documented details from unresolved contracts: if an input shape, physical unit, configuration field, or validation threshold is omitted, it is not inferred from the name. Confirm that detail from the relevant specification and add it to the interface and tests before implementation.

| Function or method | Exact extracted signature | Stub status | Contract summary | Source line |
|---|---|---|---|---:|

| `sinusoidal_positional_encoding` | `sinusoidal_positional_encoding(t_days: float | NDArray[Any], d_time: int = 16, t_max: float = 365.0) -> NDArray[Any]` | stub | Contract summary not recorded in this callable's docstring. | 39 |

| `encode_single_token` | `encode_single_token(obs: ObservationTuple, d_tok: int = 32) -> NDArray[Any]` | stub | Contract summary not recorded in this callable's docstring. | 79 |

| `tokenize_observation_set` | `tokenize_observation_set(obs_set: ObservationSet, max_tokens: int = 32, d_tok: int = 32) -> tuple[NDArray[Any], NDArray[Any]]` | stub | Contract summary not recorded in this callable's docstring. | 120 |

| `mask_observations` | `mask_observations(tokens: Any, pad_mask: Any, rho: Any, rng: Any, min_keep: int = 1) -> tuple[Any, Any]` | stub | Contract summary not recorded in this callable's docstring. | 161 |


**Coding guide — `sinusoidal_positional_encoding` (source line 39; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: PE(t, 2i)   = sin(t / 10000^(2i / d_time))
    PE(t, 2i+1) = cos(t / 10000^(2i / d_time)) Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `sinusoidal_positional_encoding` according to its recorded sequence: 1 Compute frequency vector omega_i = 1 / 10000^(2i / d_time) for i in 0..d_time/2 - 1.
    2 Compute product t * omega_i.
    3 Compute sine and cosine components and interleave.
    4 Return float32 array. Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig.d_tok=32 Tests named by the stub: tests/halo/test_benchmarks.py::test_sinusoidal_encoding. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `sinusoidal_positional_encoding` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M2 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**Coding guide — `encode_single_token` (source line 79; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: E5.1: u_ik = [y_ik, log(sigma_ik), e_mod(m_ik), gamma_t(t_ik), e_zone(z_ik)] Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `encode_single_token` according to its recorded sequence: 1 Standardize observed value according to modality reference scale.
    2 Compute log(sigma + 1e-6).
    3 Encode modality into one-hot or learned embedding vector.
    4 Compute sinusoidal positional encoding for t_days.
    5 Concatenate components and project or pad to d_tok dimension. Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig.d_tok=32 Tests named by the stub: tests/halo/test_benchmarks.py::test_token_construction. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `encode_single_token` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M2 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**Coding guide — `tokenize_observation_set` (source line 120; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: U = [u_1, u_2, ..., u_K, 0, ..., 0]
    M_pad = [True x K, False x (max_tokens - K)] Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `tokenize_observation_set` according to its recorded sequence: 1 Initialize tokens array with zeros and pad_mask with False.
    2 Loop over up to max_tokens observations in obs_set.
    3 Call encode_single_token for each observation and assign into tokens.
    4 Set corresponding pad_mask entries to True.
    5 Return (tokens, pad_mask). Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig.d_tok=32 Tests named by the stub: tests/halo/test_benchmarks.py::test_set_tokenization. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `tokenize_observation_set` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M2 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**Coding guide — `mask_observations` (source line 161; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: E5.6: M_k ~ Bernoulli(rho), rho ~ Beta(2, 2) Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `mask_observations` according to its recorded sequence: 1 Draw uniform matrix u ~ Uniform(0, 1) of shape (B, K).
    2 Create initial keep mask: keep = (u < rho.unsqueeze(1)) & pad_mask.
    3 For any row with sum(keep) < min_keep, force-keep the first min_keep valid tokens from pad_mask.
    4 Update pad_mask: new_pad_mask = keep.
    5 Do NOT zero-pad values in tokens (pad_mask handles attention gating).
    6 Return (tokens, new_pad_mask). Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig.mask_beta_a=2.0, HaloConfig.mask_beta_b=2.0, HaloConfig.min_keep_tokens=1 Tests named by the stub: tests/halo/test_encoder.py::test_permutation_invariance_and_masking. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `mask_observations` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M2 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**File-level definition of done.** All functions meet their individual gates; public module contracts have integration tests; parameter and model artifacts record versions and hashes; seeded runs are reproducible; failures are visible to callers; and scientific validation is reported separately from unit-test status.

## 20.2 farm_twin/halo/train.py — M2

Coordinates training phases, masking, optimization, validation diagnostics, and checkpoint writing. It must separate training and evaluation data and make all stochastic choices reproducible.

For train.py, the AST record is authoritative for public names, annotations, defaults, and return types. Its docstrings supply algorithms where specified. This source-aware treatment intentionally distinguishes documented details from unresolved contracts: if an input shape, physical unit, configuration field, or validation threshold is omitted, it is not inferred from the name. Confirm that detail from the relevant specification and add it to the interface and tests before implementation.

| Function or method | Exact extracted signature | Stub status | Contract summary | Source line |
|---|---|---|---|---:|

| `TrainingCurriculum.__init__` | `TrainingCurriculum.__init__(self: None, config: HaloConfig) -> None` | implemented helper | Contract summary not recorded in this callable's docstring. | 56 |

| `train_phase` | `train_phase(phase: str, model: Any, optimizer: Any, dataloader: Any, config: HaloConfig) -> dict[str, float]` | stub | Contract summary not recorded in this callable's docstring. | 60 |

| `evaluate_sbc_early_stopping` | `evaluate_sbc_early_stopping(model: Any, validation_batches: Any, threshold_p: float = 0.01) -> bool` | stub | Contract summary not recorded in this callable's docstring. | 114 |

| `run_training_pipeline` | `run_training_pipeline(config: HaloConfig, checkpoint_dir: str) -> dict[str, Any]` | stub | Contract summary not recorded in this callable's docstring. | 152 |


**Implemented helper `TrainingCurriculum.__init__`.** This callable is not flagged as a `NotImplementedError` stub by the AST check. Its exact current signature is in the table; preserve its behavior and add a focused regression test before any change. This status is a source inspection result, not scientific validation.


**Coding guide — `train_phase` (source line 60; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: Algorithm 1 (Appendix B):
    For each mini-batch (U, c_z, w, theta):
      Sample rho ~ Beta(2, 2)
      U_masked, mask = mask_observations(U, pad_mask, rho)
      e_z = SetEncoder(U_masked, mask, c_z, w)
      L = PosteriorHead.loss(theta, e_z)
      Grad clip norm 5.0
      AdamW step with cosine decay Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `train_phase` according to its recorded sequence: 1 Iterate over mini-batches from dataloader.
    2 Sample dropout keep-probability rho ~ Beta(config.mask_beta_a, config.mask_beta_b).
    3 Apply mask_observations to tokens.
    4 Forward pass through SetEncoder to compute e_z.
    5 Compute posterior loss (NLL or Flow Matching MSE).
    6 Backward pass, clip gradients to config.grad_clip_norm=5.0.
    7 Optimizer step and learning rate update. Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig: lr=3e-4, wd=1e-4, grad_clip_norm=5.0, batch_size=512. Tests named by the stub: tests/halo/test_benchmarks.py::test_training_step. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `train_phase` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M2 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**Coding guide — `evaluate_sbc_early_stopping` (source line 114; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: SBC rank r_j = sum_{m=1}^M 1[theta_{m, j} < theta^*_{j}] ~ Uniform(0, M) Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `evaluate_sbc_early_stopping` according to its recorded sequence: 1 Draw M=256 posterior samples for each validation batch.
    2 Compute fractional ranks of true parameters theta^*.
    3 Perform 1-sample Kolmogorov-Smirnov test against uniform distribution.
    4 Return True if p_min > threshold_p. Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig Tests named by the stub: tests/halo/test_benchmarks.py. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `evaluate_sbc_early_stopping` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M2 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**Coding guide — `run_training_pipeline` (source line 152; Currently a NotImplementedError stub.).** Contract: This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it. Equation: The source stub explicitly flags this formulation for specification lookup; do not implement it until resolved against the cited technical reference. Source note: run_training_pipeline formulation. Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `run_training_pipeline` according to its recorded sequence: 1 Execute P0 (FastTwin pretraining).
    2 Execute P1 (amortized training on 1e6 FastTwin tuples).
    3 Execute P2 (true simulator fine-tuning with discrepancy delta).
    4 Execute P3 (hierarchical pooling training).
    5 Execute P4 (targeted SNPE round if needed).
    6 Execute P5 (season-blocked conformal calibration).
    7 Compute SHA-256 weight hash and write model card JSON. Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: HaloConfig Tests named by the stub: tests/halo/test_benchmarks.py. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `run_training_pipeline` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The M2 toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.


**File-level definition of done.** All functions meet their individual gates; public module contracts have integration tests; parameter and model artifacts record versions and hashes; seeded runs are reproducible; failures are visible to callers; and scientific validation is reported separately from unit-test status.

## 20.2 farm_twin/halo/types.py — M0

Defines the typed observation and posterior records shared across the package. It is the boundary where values, uncertainty, modalities, times, and provenance acquire stable meanings; downstream code should not re-infer those meanings from array position.

For types.py, the AST record is authoritative for public names, annotations, defaults, and return types. Its docstrings supply algorithms where specified. This source-aware treatment intentionally distinguishes documented details from unresolved contracts: if an input shape, physical unit, configuration field, or validation threshold is omitted, it is not inferred from the name. Confirm that detail from the relevant specification and add it to the interface and tests before implementation.

| Function or method | Exact extracted signature | Stub status | Contract summary | Source line |
|---|---|---|---|---:|

| `ObservationSet.count` | `ObservationSet.count(self: None) -> int` | implemented helper | Contract summary not recorded in this callable's docstring. | 64 |

| `ObservationSet.by_modality` | `ObservationSet.by_modality(self: None, modality: Modality) -> list[ObservationTuple]` | implemented helper | Contract summary not recorded in this callable's docstring. | 67 |


**Implemented helper `ObservationSet.count`.** This callable is not flagged as a `NotImplementedError` stub by the AST check. Its exact current signature is in the table; preserve its behavior and add a focused regression test before any change. This status is a source inspection result, not scientific validation.


**Implemented helper `ObservationSet.by_modality`.** This callable is not flagged as a `NotImplementedError` stub by the AST check. Its exact current signature is in the table; preserve its behavior and add a focused regression test before any change. This status is a source inspection result, not scientific validation.


**File-level definition of done.** All functions meet their individual gates; public module contracts have integration tests; parameter and model artifacts record versions and hashes; seeded runs are reproducible; failures are visible to callers; and scientific validation is reported separately from unit-test status.

## 20.2 farm_twin/halo/__init__.py — shared package

Marks the HALO package and exposes its package boundary. It currently declares no callable API; importing the package must remain free of heavy optional side effects.

For __init__.py, the AST record is authoritative for public names, annotations, defaults, and return types. Its docstrings supply algorithms where specified. This source-aware treatment intentionally distinguishes documented details from unresolved contracts: if an input shape, physical unit, configuration field, or validation threshold is omitted, it is not inferred from the name. Confirm that detail from the relevant specification and add it to the interface and tests before implementation.

| Function or method | Exact extracted signature | Stub status | Contract summary | Source line |
|---|---|---|---|---:|

| — | No callable definitions | package marker | This file declares no function contract. | — |


No callable is declared in this package initializer. Keep imports side-effect-light and preserve the module boundary.


**File-level definition of done.** All functions meet their individual gates; public module contracts have integration tests; parameter and model artifacts record versions and hashes; seeded runs are reproducible; failures are visible to callers; and scientific validation is reported separately from unit-test status.

## 20.2 farm_twin/halo/config.py — M0

Collects architecture, prior, simulation, masking, and training choices in a validated configuration object. Treat it as an experiment manifest: changing a field can change the statistical procedure and therefore belongs in a hashed, versioned run record.

For config.py, the AST record is authoritative for public names, annotations, defaults, and return types. Its docstrings supply algorithms where specified. This source-aware treatment intentionally distinguishes documented details from unresolved contracts: if an input shape, physical unit, configuration field, or validation threshold is omitted, it is not inferred from the name. Confirm that detail from the relevant specification and add it to the interface and tests before implementation.

| Function or method | Exact extracted signature | Stub status | Contract summary | Source line |
|---|---|---|---|---:|

| — | No callable definitions | package marker | This file declares no function contract. | — |


No callable is declared in this package initializer. Keep imports side-effect-light and preserve the module boundary.


**File-level definition of done.** All functions meet their individual gates; public module contracts have integration tests; parameter and model artifacts record versions and hashes; seeded runs are reproducible; failures are visible to callers; and scientific validation is reported separately from unit-test status.

## 20.2 farm_twin/halo/plotpure/__init__.py — M6

Marks the PlotPure subpackage. The initializer currently declares no callable API; processing remains in focused geometry, mixture, temporal, unmixing, operator, and baseline modules.

For plotpure/__init__.py, the AST record is authoritative for public names, annotations, defaults, and return types. Its docstrings supply algorithms where specified. This source-aware treatment intentionally distinguishes documented details from unresolved contracts: if an input shape, physical unit, configuration field, or validation threshold is omitted, it is not inferred from the name. Confirm that detail from the relevant specification and add it to the interface and tests before implementation.

| Function or method | Exact extracted signature | Stub status | Contract summary | Source line |
|---|---|---|---|---:|

| — | No callable definitions | package marker | This file declares no function contract. | — |


No callable is declared in this package initializer. Keep imports side-effect-light and preserve the module boundary.


**File-level definition of done.** All functions meet their individual gates; public module contracts have integration tests; parameter and model artifacts record versions and hashes; seeded runs are reproducible; failures are visible to callers; and scientific validation is reported separately from unit-test status.

## 20.3 Milestone checkpoints and failure triage

The checklist gates are research acceptance criteria, not current results. Tests must be built before the implementation and must fail on a deliberate broken variant. Thresholds for posterior diagnostics should be preregistered from the simulator and sample size rather than selected after inspecting results.


| Milestone | Minimum measurable checkpoint | First triage question |
|---|---|---|

| M0 | Prior support, seeded weather/observation generation, and pinned simulator output reproduce their fixtures. | Do inputs and parameter transforms match the declared units and support? |

| M1 | Baseline runs end to end; SBC, TARP, C2ST, and amortization metrics are independently tested. | Is failure due to model calibration, too few simulations, or implementation error? |

| M2 | Token masks, permutation contracts, log density, sampling, and held-out SBC are checked at each masking regime. | Are axes, log-Jacobians, masks, or training/evaluation splits wrong? |

| M3 | Global and local posterior shapes and loss terms are verified against a toy hierarchy and analytic cases. | Is shrinkage caused by the intended shared prior or accidental parameter tying? |

| M4 | Injected bias, timing shift, and scale discrepancy are detectable; intervals are season-block calibrated. | Does typicality reject unsupported evidence, and are intervals still calibrated? |

| M5 | Greedy design ranks candidates reproducibly and agrees with an enumerated toy design optimum. | Are costs, feasibility, posterior draws, and utility defined consistently? |

| M6 | Geometry and mixture conservation tests pass; cover uncertainty responds to mixed-pixel support. | Are CRS, PSF weights, mixture endmembers, or pure-pixel assumptions wrong? |

| M7 | Versioned artifacts load through the chosen backend and the promotion gate can reject unsupported candidates. | Is the candidate being served before independent approval or outside its trained range? |


A general triage order is: verify input hashes and schema; verify dimensions and units; reproduce a small hand-checkable case; test random-number determinism; compare the first intermediate that diverges; then inspect training/validation separation. Do not address a calibration failure by widening a tolerance. If a result fails on held-out evidence but passes on training simulations, report the limitation and block promotion. If a subprocess model is unavailable, keep its audit state explicitly NOT RUN.

## 20.4 Integration with the rest of the repository

`farm_twin/halo/interfaces.py` is the contract bridge to the existing simulator, emulator, observation store, and promotion gate. The source signature table above records those protocols exactly. The adapter must preserve the existing distinction between reference and experimental engines; it must use the `ObservationStore` seam described in `docs/HALO_READINESS.md`; it must honor the emulator's `in_range` guard; and it must hand a candidate to the promotion gate without directly promoting it. Current source-grounded integration status and measurements are in `docs/HALO_READINESS.md`, `docs/benchmarks/`, and the relevant tests. Those records describe external seams only and do not establish a working HALO model.

The simulator wrapper in `sim/aquacrop_wrapper.py` is not permission to rewrite AquaCrop. Its results must be traceable to pinned inputs, model code, weather, parameters, and seeds. The external audit runner is a separate process boundary and can remain unavailable when the executable or licence is unavailable. PlotPure inputs must preserve exact plot geometry, coordinate reference system, pixel support, and uncertainty; the approximate 10 m pixel size does not turn sub-pixel plot cover into a direct plot measurement.

## 20.5 Labs 20.M0–20.M7

The milestone labs use deliberately small generic examples. Every lab has an exact toy function signature, starter, tests, graded hints, and an ignored private reference and mutant. The lab contract is not the HALO signature.


**Lab 20.M0 — Prior sampler and noisy observation process.** Its complete task appears in `docs/book/labs/lab20_m0_prior_observation/README.md` immediately after this chapter section. The guide specifies the learner signature, shapes, implementation steps, progressive hints, Windows command, expected behavior, edge cases, extension tasks, and conceptual HALO link. The exercise uses generic seeded inputs only. The checker also tries a deliberately faulty implementation so that import success alone cannot be mistaken for meaningful tests.


**Lab 20.M1 — Fixed-summary posterior estimator and SBC.** Its complete task appears in `docs/book/labs/lab20_m1_summary_npe_sbc/README.md` immediately after this chapter section. The guide specifies the learner signature, shapes, implementation steps, progressive hints, Windows command, expected behavior, edge cases, extension tasks, and conceptual HALO link. The exercise uses generic seeded inputs only. The checker also tries a deliberately faulty implementation so that import success alone cannot be mistaken for meaningful tests.


**Lab 20.M2 — Set encoder feeding a conditional affine flow.** Its complete task appears in `docs/book/labs/lab20_m2_set_encoder_flow/README.md` immediately after this chapter section. The guide specifies the learner signature, shapes, implementation steps, progressive hints, Windows command, expected behavior, edge cases, extension tasks, and conceptual HALO link. The exercise uses generic seeded inputs only. The checker also tries a deliberately faulty implementation so that import success alone cannot be mistaken for meaningful tests.


**Lab 20.M3 — Two-level hierarchical pooling.** Its complete task appears in `docs/book/labs/lab20_m3_hierarchy/README.md` immediately after this chapter section. The guide specifies the learner signature, shapes, implementation steps, progressive hints, Windows command, expected behavior, edge cases, extension tasks, and conceptual HALO link. The exercise uses generic seeded inputs only. The checker also tries a deliberately faulty implementation so that import success alone cannot be mistaken for meaningful tests.


**Lab 20.M4 — Discrepancy injection and typicality.** Its complete task appears in `docs/book/labs/lab20_m4_discrepancy/README.md` immediately after this chapter section. The guide specifies the learner signature, shapes, implementation steps, progressive hints, Windows command, expected behavior, edge cases, extension tasks, and conceptual HALO link. The exercise uses generic seeded inputs only. The checker also tries a deliberately faulty implementation so that import success alone cannot be mistaken for meaningful tests.


**Lab 20.M5 — Greedy expected information gain.** Its complete task appears in `docs/book/labs/lab20_m5_greedy_eig/README.md` immediately after this chapter section. The guide specifies the learner signature, shapes, implementation steps, progressive hints, Windows command, expected behavior, edge cases, extension tasks, and conceptual HALO link. The exercise uses generic seeded inputs only. The checker also tries a deliberately faulty implementation so that import success alone cannot be mistaken for meaningful tests.


**Lab 20.M6 — Non-negative mixed-pixel unmixing.** Its complete task appears in `docs/book/labs/lab20_m6_nnls_unmixing/README.md` immediately after this chapter section. The guide specifies the learner signature, shapes, implementation steps, progressive hints, Windows command, expected behavior, edge cases, extension tasks, and conceptual HALO link. The exercise uses generic seeded inputs only. The checker also tries a deliberately faulty implementation so that import success alone cannot be mistaken for meaningful tests.


**Lab 20.M7 — Integration harness and protocols.** Its complete task appears in `docs/book/labs/lab20_m7_integration_harness/README.md` immediately after this chapter section. The guide specifies the learner signature, shapes, implementation steps, progressive hints, Windows command, expected behavior, edge cases, extension tasks, and conceptual HALO link. The exercise uses generic seeded inputs only. The checker also tries a deliberately faulty implementation so that import success alone cannot be mistaken for meaningful tests.


## Common mistakes

Treating the milestone checklist as proof that the code works is the central project-specific mistake. The list is a plan, and the status in this checkout remains stub until tests and implementation evidence say otherwise. Do not let an AST-derived signature masquerade as a tensor-shape specification when the docstring does not state shapes. Do not silently map an unavailable field into zero, switch to another crop engine, drop a mask, or promote a model because it produces a narrow posterior. Finally, synthetic tests establish code behavior under synthetic inputs; only independent, appropriately collected field evidence can support claims about real plots.

- Skipping the reference fixture and beginning with a large batch makes numerical mismatches hard to localize.
- Using one random seed for every independent simulation can create dependent samples and misleading calibration diagnostics.
- Fitting preprocessing on all seasons leaks information into validation.
- Applying conformal intervals to randomly split rows violates the intended season-block assumptions.
- Treating an external audit timeout as a successful comparison hides missing evidence.
- Treating one mixed satellite pixel as a direct plot measurement ignores spatial support and mixture uncertainty.

## Key takeaways

The implementation guide has a deliberately conservative interpretation: signatures define a software boundary; specification equations define scientific behavior; tests provide executable evidence; and field validation is a separate level. Maintain that separation as the project grows.

- HALO's roadmap is ordered M0 through M7, with explicit branches for design and PlotPure.
- All signatures and available stub docstrings are extracted from AST, not retyped.
- A function may have arguments but still lack sufficient shape or unit documentation.
- Diagnostics answer distinct questions and require held-out, season-aware designs.
- Experimental-discrepancy and sub-pixel models must preserve uncertainty and visible limitations.
- Artifact registration and promotion are separate decisions.
- The repository currently has a HALO skeleton, not a validated operational inference engine.

The inventory is also a review checklist: a future pull request can compare changed contracts with their callers and tests before a model is wired into inference. A count of completed unit tests should never be substituted for a scientific validation claim, and missing inputs should remain explicitly unavailable rather than represented as plausible-looking numbers.

## Study questions

1. Why must a signature table be generated from AST rather than manually copied?
2. What evidence is needed before advancing from M0 to M1?
3. Explain the difference between an interface protocol and a working scientific model.
4. Why must the tokenizer preserve provenance and masks?
5. Which tests can reveal a missing flow log-determinant?
6. Why does passing SBC under a simulator not validate that simulator?
7. How can conformal intervals become invalid under random row splitting?
8. What does the emulator `in_range` guard protect against?
9. Why is satellite pixel cover not automatically a plot-level measurement for a sub-pixel plot?
10. What evidence must be present before an artifact reaches the promotion gate?

Answers are in Appendix E2. Read Chapter 21 for tuple generation, masking curriculum, and compute limits.

## Source notes

Signature inventory comes from `tools/book_halo_sigs.py` over all Python files under `farm_twin/halo/`. Module responsibilities and milestone assignments are taken from `farm_twin/halo/README_HALO.md` and `IMPLEMENTATION_CHECKLIST.md`; measured readiness statements refer to `docs/HALO_READINESS.md`, dated benchmark artifacts, and the test paths named in those sources. The contents of every module were inspected before generating this guide. No HALO source file was modified.

A source line is a navigation aid and may shift as the code evolves; the generated signature is the more durable contract key. Function bodies and imported types should still be inspected directly at review time. The chapter's technical claims intentionally defer to versioned specifications, tested implementation evidence, and the recorded limitations rather than treating the plan as completed work.

Where an external tool or data source is not configured, that stage should retain its explicit unavailable status. A stub's existence is useful planning information, but it does not authorize a fallback model or an unreported synthetic replacement.
