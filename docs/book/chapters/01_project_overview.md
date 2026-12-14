# 01 — A farm is a system, not a crop list

## What you will learn

This chapter gives you a map of the Farm Digital Twin before the later chapters unpack its mathematics and code. You will learn what a digital twin means in this project, why the pilot is intentionally small, how evidence is distinguished from estimates and model output, and why a scientifically honest prototype can be useful without being a field validated advisory service. You will also see how the four project specifications divide work among agricultural models, software architecture, experiments, and the future HALO inference layer. The goal is not to memorize module names. It is to leave with a reliable mental model: what enters the system, what a simulation is allowed to claim, how a decision would change the property, and what evidence would be needed to trust that decision. You should be able to read a project status row and tell whether it supports a software, integration, or scientific claim, then locate the source file or result artifact that backs it.

## Prerequisites

You need basic Python reading ability and a working sense of what a property, plot, crop season, measurement, and simulation are. No agronomy degree is required. When this book introduces a statistical term, it will define it and then connect it to a farm example. You should be comfortable with units such as metres, millimetres, kilograms, and rupees, but you do not need to know Indian land units in advance: local units are configuration at the boundary, not constants in the scientific engine. Keep a notebook for questions whose answers depend on field evidence. Distinguishing a missing fact from a zero is one of the central engineering habits in this project. The technical chapters use linear algebra, probability, and optimization in increasing depth; each section defines symbols before using them and includes a worked interpretation. You can read the architecture and software chapters first, but the uncertainty and HALO parts assume that you can follow vectors, distributions, and an objective function.

## Labs in this chapter

The catalogue does not assign a programming lab to Chapter 1 because the best first exercise is to inspect the repository rather than implement a scientific algorithm before its contracts are understood. Use the study questions as a map-making task: draw one property as plots, annotate which values are measured or missing, and mark the code boundary that would read each one. Then compare your sketch with `docs/spec_to_repo_map.md` and the evidence table in `FINAL_REPORT.md`. This is deliberately a reading exercise, not a hidden sixth status level. The hands-on programming labs begin in Chapter 6, once the book has defined probability, likelihood, and posterior inference. The implementation labs in later chapters are separate toy exercises; they never modify `farm_twin/` or the HALO stubs. Record one example from the demo where a value is only estimated, then name the field observation that could replace it and the test that would protect the provenance label.

## Chapter in brief

A digital twin is a model linked to a particular physical asset through evidence, state, and updates. Here the asset is an agricultural property composed of plots and infrastructure. The initial pilot describes a small arid-zone property near Jodhpur, Rajasthan; its plot sizes are important because two plots are smaller than a Sentinel-2 pixel. The software aims to join soil, water, weather, crop, solar, finance, and decision models through a shared state representation. It labels values by provenance and keeps observed records separate from simulation outputs. The repository currently has a runnable local application and passing software fixtures, but it does not have the field data, scientific validation, and operational inputs needed to claim a farm advisory product. The reference wheat simulator matches a supplied simulator fixture; that is a narrower statement than predicting a real farmer’s yield accurately. This summary follows `docs/spec_digest.md`, `docs/spec_to_repo_map.md`, and the evidence limits in `FINAL_REPORT.md`; revisit these sources if the code or results change.

## The object being modelled

Think of a digital twin as a carefully maintained ledger of the property plus a set of models that ask “what could happen if?” The ledger describes identity, boundaries, soil layers, water sources, assets, and dated interventions. A model may use that state to estimate the result of a crop season, an irrigation schedule, or a solar layout. A twin differs from a one-off calculator because its outputs are tied to a versioned property state and can be compared later with observations. It also differs from a dashboard: displaying a number does not establish where it came from, whether it is uncertain, or whether it can be acted on.

The property is not represented by one average soil value. The hierarchy is **Generic → Regional → Farm → Plot**, and later extensions may add zones inside a plot. Generic parameters are defaults, regional parameters represent defensible local evidence, and farm or plot values should replace them only when evidence supports that refinement. If a soil report is missing, a system may use a documented generic prior for an exploratory simulation, but it must not relabel that prior as a laboratory measurement. A reader should be able to ask which level supplied a value and which evidence would change it. The hierarchy is recorded in `docs/spec_to_repo_map.md`; future implementations should preserve it when a plot receives new measurements.

The common state is intended to hold the quantities that connect domains. A crop decision changes planted area, water demand, nutrient uptake, biomass, costs, revenue assumptions, and future soil conditions. A solar decision changes occupied land, radiation, shade, power generation, infrastructure costs, and potentially crop response. These are causal links, not separate recommendation cards. Figure 1.1 sketches the intended loop: data informs state; models estimate consequences; a decision leads to an approved action; observations after that action can support later calibration. The diagram describes the architecture goal. It does not claim that every feedback edge is already operational.

<figure class="figure"><img src="fig/ch01_system_scope.svg" alt="Evidence flows through shared farm state and scientific models to risk-aware decisions; recorded interventions and observations feed future calibration."><figcaption class="caption">Figure 1.1. The intended Farm Twin evidence, state, model, decision, and observation loop. The diagram is an architectural target; individual links have different implementation status.</figcaption></figure>

## The pilot and why its scale matters

The pilot location is Jodhpur, north-west India, at 26.2389° N and 73.0243° E. The project records Asia/Kolkata as its civil time zone and uses UTM Zone 43N, EPSG:32643, for local metric geometry. The pilot contains nominal plots of 800, 600, and 1,300 square feet. Applying the exact boundary conversion ($1\;\mathrm{ft}^2=0.09290304\;\mathrm{m}^2$) gives about 74.32, 55.74, and 120.77 square metres, respectively. These values follow Section 1 of `docs/spec_digest.md`. They are nominal areas converted from the brief; the demo polygons are illustrative and are not surveyed field boundaries, as `docs/RUN_NOW.md` explains.

Scale changes what a satellite observation can mean. A Sentinel-2 pixel is about 100 square metres for the relevant bands. The first two plots are sub-pixel: a raster cell can include the plot, soil outside it, a boundary, or adjacent vegetation. Plot three is slightly larger than one such cell, which still does not mean that a single pixel is a clean plot measurement. The book therefore treats mixed pixels as a first-class uncertainty problem. A pixel average is not automatically the plot’s pure crop signal, and multiplying a coarse image by plot area does not make that signal more spatially precise.

Small plots also make edge effects meaningful. Paths, walls, shade, nearby structures, and irregular polygon boundaries can occupy a large fraction of the cultivated area. A spacing recommendation that ignores a border may put plants outside the usable geometry or claim too many rows. A water budget expressed only at property scale can hide a plot-specific shortage. The pilot is consequently a useful architectural stress test: it forces the software to retain geometry, local provenance, and spatial support rather than pretending every farm is a large homogeneous field.

| Pilot item | Value | Interpretation |
|---|---:|---|
| Reference location | 26.2389° N, 73.0243° E | Jodhpur pilot coordinates in the project digest |
| Plot 1 | 800 ft² ≈ 74.32 m² | Smaller than a 100 m² Sentinel-2 pixel |
| Plot 2 | 600 ft² ≈ 55.74 m² | Smaller than a 100 m² Sentinel-2 pixel |
| Plot 3 | 1,300 ft² ≈ 120.77 m² | Slightly larger than one nominal pixel; not a pure pixel guarantee |
| Local projected CRS | EPSG:32643 | Metric geometry for the pilot, not a global CRS hard-coded into science |

## What the system is meant to cover

The intended platform spans the property rather than choosing a single crop. Its domain includes arbitrary plot geometries, plot-specific soil reports, crop selection and rotation, soil chemistry and carbon, water balances, irrigation, weather and climate, solar generation, agrivoltaic layouts, infrastructure, finance, uncertainty, risk, and optimization. An intervention should ultimately have a time and place: for example, a dated irrigation event applied to a selected plot. The output should connect predicted water and crop responses to costs and future state rather than emit a disconnected “best crop” label.

Four research objectives hold the architecture together. First, the twin must be hierarchical and continuously calibrated: generic assumptions can be refined by regional, farm, and plot evidence while parameter uncertainty and calibration history remain visible. Second, scientific modules must exchange a common FarmState so interventions propagate across domains. Third, whole-property choices must account for financial return, downside risk, water sustainability, soil health, and environmental impact. Fourth, learning must close the intervention loop without overwriting observations or promoting unvalidated calibration. The later chapters examine each objective through concrete modules, equations, tests, and unresolved gaps.

This scope is an ambition, not a claim that the current build has implemented every item. In particular, model code, integrated services, input coverage, validation evidence, and user interface readiness are separate. The local demo can draw a polygon and persist it through a PostGIS API, but that does not provide measured soil hydraulic parameters. A working solar calculation does not validate crop response under panels. A configured weather provider does not guarantee that every requested variable is available or correct. A decision interface should say when the evidence needed for a result is missing.

## Provenance is part of the data type

Every value entering the twin belongs to one of five provenance classes. **MEASURED** means a physical observation such as a local sensor reading or weighed harvest. **IMPORTED** means a value received from a provider or an uploaded source. **ESTIMATED** means a value derived by a stated method, with uncertainty. **MODEL_PREDICTED** means the output of a named model and parameter set. **MISSING** means that no value is available. These labels are not decorative metadata: they tell a service what it can safely compare, combine, calibrate, or show to a user.

A useful algebraic invariant is that MISSING corresponds to `None`, never to numerical zero. Zero rainfall is a measured amount; missing rainfall is an unknown amount. Treating them as equal would create false dry days and distort a season water balance. An estimate must keep its method and uncertainty, and a prediction must retain the model and parameter-set version. Parent identifiers describe which upstream values contributed to a derived result. This is the beginning of reproducibility: a future reader can trace a number back through the inputs and transformations that produced it.

The code makes this distinction explicit in `farm_twin/core/provenance.py`. `ValueSource` defines the five labels, `Quantified` couples an optional value to a unit and provenance record, and its `missing_has_no_value` validator enforces the equivalence between a missing label and a `None` value. The constructor helpers `measured`, `imported`, `estimated`, `predicted`, and `missing` make the intended provenance visible at call sites. `require_measured` rejects values that are not measured or imported when a calculation requires evidence. Database mappings further keep observations, estimates, and predictions in physically separate tables.

```python path=farm_twin/core/provenance.py lines=58-64
class ValueSource(str, Enum):
    MEASURED = "MEASURED"
    IMPORTED = "IMPORTED"
    ESTIMATED = "ESTIMATED"
    MODEL_PREDICTED = "MODEL_PREDICTED"
    MISSING = "MISSING"
```

The excerpt is a small interface, not the whole provenance implementation. Its purpose is to make source categories easy to inspect and difficult to silently collapse into an unlabelled float. The implementation in the cited module also validates uncertainty kinds, constrains stored ensembles to small sizes, and checks that estimated values carry uncertainty. `tests/test_core.py` exercises provenance upgrades and missing values; the broader domain test suite checks that a missing value cannot be confused with zero. Chapter 5 returns to source adapters and their quality limits, while Chapter 16 explains how tests make such invariants executable.

## Four status words with different meanings

This book uses four implementation levels. **Coded** means a source implementation exists. **Tested** means the listed tests were actually run and passed. **Integrated** means the module was exercised through its real boundary, such as a database, worker, or user interface. **Validated** means credible scientific or field evidence supports the model for the stated use. A unit test can prove that an equation implementation follows its specified behavior on selected inputs; by itself, it cannot prove that the equation and parameters predict Jodhpur plots accurately.

The project status report deliberately leaves scientific validation false unless an evidence link justifies it. The final edition report describes a runnable software foundation and lists missing field data, provider configuration, and research acceptance work. Treat “the code ran” and “the model is right for this farm” as distinct statements. For example, the AquaCrop-OSPy adapter matches the supplied Tunis wheat simulator fixture under its stated tolerances. This establishes simulator-fixture conformance for that case. It does not establish observed wheat yields in Rajasthan, other crop configurations, or the accuracy of every internal daily variable.

The distinction should also constrain product language. A user interface can display a recommendation even when the underlying data are estimated; the provenance label and uncertainty must remain visible. Agents must call tested services and cannot manufacture scientifically plausible values. A “validated” label should be backed by a validation protocol, a data split that respects seasons and fields, metrics, and a result artifact. If a required check is not available, the honest state is NOT RUN or NOT MEASURED. This vocabulary is a compact contract between developers, agronomists, reviewers, and users.

## Four specifications, four different jobs

The project keeps four authoritative PDFs under `docs/specs/`. The **Farm Digital Twin Master Technical Reference** supplies the broad domain architecture, mathematical formulations, equations, units, and scientific background. The **FarmTwin V2 Prompt Series** turns that design into sequential implementation and acceptance work. **Build Your Own Farm Brain** focuses on experimental evidence, reproducibility, algorithm comparisons, and lessons from earlier prototypes. The **HALO Technical Model Specification** defines future neural simulation-based inference requirements, diagnostics, and milestone interfaces; it does not mean those internals have been implemented.

The `docs/spec_digest.md` file is a navigation aid that consolidates constants, fixture values, tolerances, and unresolved boundaries. It helps an engineer find the relevant reference section quickly, but when a calculation depends on a detail absent from the digest, consult the corresponding PDF section. `docs/spec_to_repo_map.md` connects logical components to concrete modules, including the ET0 implementation, the native crop kernel, the AquaCrop adapter, the solar and finance modules, and the HALO stubs. A map is not evidence that a module is complete; use it together with source, tests, result artifacts, and the four-level status.

| Source | Main role in the book | How to use it |
|---|---|---|
| `docs/specs/FarmDigitalTwin_Master_Technical_Reference.pdf` | Domain and scientific reference | Verify exact equations, symbols, assumptions, units, and boundary conditions |
| `docs/specs/FarmTwin_V2_Prompt_Series.pdf` | Implementation sequence | Understand module contracts, test expectations, and stage order |
| `docs/specs/Build_Your_Own_Farm_Brain.pdf` | Experiment and research record | Separate verified results from early prototypes and synthetic fixtures |
| `docs/specs/HALO_Technical_Model_Specification.pdf` | Future inference design | Learn the intended architecture without mistaking stubs for working inference |
| `docs/spec_digest.md` and `docs/spec_to_repo_map.md` | Compact navigation | Locate constants and implementation files, then confirm the underlying evidence |

## The honest state of this edition

At the latest recorded verification, the Python test suite passed 258 tests, skipped 17, and reported 3 strict expected failures. Whole-package line statement coverage was 70%, below the 75% goal. The React planner had 46 unit tests, a production build, and a desktop/mobile Playwright matrix with 25 passes and one expected desktop-only skip. The local PostGIS-backed stack returned healthy health and readiness responses. These are software measurements from `FINAL_REPORT.md` and the dated run log, not claims about field performance.

The current crop engine is AquaCrop-OSPy 3.1.2, selected as the default reference adapter. Three native-engine Tunis regression tests remain strict xfails because the native implementation diverges from the reference. The emulator was assessed against season-blocked simulator outcomes but was NOT PROMOTED: coverage, physical-sanity, and range gates failed in the later D1 audit. The exact performance benchmark found that 100 repeated reference-engine calls on the bundled 243-day fixture took about 200.26 seconds; the one-second target therefore failed. Long-horizon whole-property simulation was NOT RUN because the required forcing and batch runner were unavailable. These figures come from `RESULT_W2A.md`, `docs/benchmarks/d1_year_blocked_aquacrop_fasttwin_20_181.json`, and `docs/benchmarks/edition1_performance.json`; the benchmark used repeated identical inputs and is throughput evidence, not a field evaluation. The year-blocked artifact keeps code, data, simulator, parameter-range, and seed metadata together so the comparison can be reproduced and its generalization limits inspected. No number should be copied without carrying its scope with it.

Other boundaries are equally important. Agmarknet and IMD need configuration or real files. DSSAT has no installed executable. A malware scanning service is not configured. Plot-specific survey, soil, weather, and harvest evidence is absent. Agrivoltaic crop response, regional crop parameter analogs, and several soil and nutrient responses remain experimental or unvalidated. No economic recommendation can invent a tariff or mandi price. HALO internals remain explicit `NotImplementedError` stubs. These are not small footnotes; they define which outputs the running software can responsibly support.

The list also contains measurable engineering gaps rather than scientific ones. The full type-checker result after the latest code changes could not be obtained in the Windows environment, and hosted CI was not run. The saved Docker type baseline predates the newest non-HALO integration code. Dependency consistency passed, but a vulnerability scanner was not run because `pip-audit` was unavailable. The engineering record keeps these states visible so the next person can reproduce the check instead of trusting an optimistic status badge.

## How to read a result in this book

Every reported number should answer four questions: what inputs were used, which implementation produced it, which comparison or tolerance defines success, and what the result does not establish. A golden fixture is an expected numeric output for a specified input and model version. Passing it is valuable because it detects drift in code, dependencies, or units. But golden agreement can still occur with simulator-generated data and does not validate the model against the field. Conversely, a failed golden test is not permission to loosen tolerance; diagnose the first divergence, units, initialization, and boundary conditions.

When a chapter says a model is “implemented,” read the accompanying evidence level. When it says “the project measured,” find the named JSON or result Markdown file and check its provenance hashes, seeds, split design, and limitations. When it says “the specification requires,” distinguish that requirement from measured behavior. These verbs keep architecture, implementation, experiment, and validation separate. Later chapters use the same discipline even when discussing promising methods such as neural posterior estimation or quantum generative models.

## Common mistakes

The first mistake is to call a property model a crop recommender. A crop choice changes water demand, crop rotation, soil nutrient flows, costs, revenue assumptions, and the next season’s starting conditions. If these effects are calculated in disconnected tools, the output is not a farm-level twin. The second mistake is to interpret a nominal plot area or generated demo polygon as a surveyed boundary. The application deliberately labels the pilot geometry as illustrative, and geometry uncertainty matters for area allocation and spatial observations.

The third mistake is to treat each row in a database as though it were a measured fact. A row may be imported, estimated, model predicted, or missing. Removing those distinctions causes leakage into calibration and can make a model appear to validate itself against its own predictions. The fourth mistake is to equate a fixture pass with field validation. A fixture checks reproducibility against a known reference; it does not supply local field evidence. The fifth mistake is to hide a warning because it makes the interface look less polished. If the agrivoltaic response is experimental or the observation is a mixed pixel, the user needs that context at the point where a decision is made.

One more error is to believe that “region independent” means “location free.” The engine should not contain Jodhpur-specific equations, coordinates, or prices as universal constants. However, a useful simulation still needs an explicit location, time zone, coordinate reference system, climate forcing, soil profile, water source, and management record. Region independence is the ability to supply those as data and configuration while retaining the same scientific contracts. It is not permission to run without them or to substitute a convenient neighboring region silently.

## Key takeaways

- The twin models an entire property as plots, assets, soil, water, crops, energy, finance, and dated actions; it is broader than a crop selector.
- Generic and regional assumptions are not plot measurements. The hierarchy retains their level and lets stronger evidence refine them.
- The Jodhpur pilot’s first two nominal plots are smaller than a 100 m² Sentinel-2 pixel, so mixed-pixel uncertainty is part of the problem definition.
- Provenance is an invariant: `MISSING` means no value, estimates carry method and uncertainty, and model predictions stay separate from observations.
- Coded, tested, integrated, and validated describe different kinds of evidence; no one level implies the next.
- The reference wheat fixture supports a simulator-conformance claim, not field validation or transfer to other crops.
- The final report records a runnable foundation and explicit gaps; unrun checks and unavailable real inputs remain visible.
- HALO is a future design boundary and stub skeleton, not a functioning posterior engine in this edition.

## Study questions

1. Why is a digital twin more than a dashboard or a one-off crop calculator?
2. Give one example in which a crop choice changes a second domain and a later season’s state.
3. Why does a 74 m² plot not produce a pure Sentinel-2 observation simply because it has a polygon boundary?
4. Explain the difference between ESTIMATED and MODEL_PREDICTED provenance and name information each needs to retain.
5. What does the AquaCrop-OSPy wheat fixture pass establish, and what does it leave unproven?
6. State the difference between tested and scientifically validated using a concrete project example.
7. Why is region independence compatible with requiring explicit local weather, soil, time zone, and prices?
8. Name two implementation gaps that block an operational field advisory, and identify the kind of evidence or configuration each needs.

Answers are in Appendix E1. The next chapter traces one request through the user interface, API, worker, scientific service, and database so that this conceptual system map becomes a concrete software path.

## Source notes

Project facts and design goals in this chapter come from `docs/spec_digest.md`, `docs/spec_to_repo_map.md`, the four PDFs in `docs/specs/`, `FINAL_REPORT.md`, `docs/UPDATE_LOG.md`, `RESULT_W2A.md`, and `docs/benchmarks/edition1_performance.json` and `docs/benchmarks/d1_year_blocked_aquacrop_fasttwin_20_181.json`. The runnable code example is extracted from `farm_twin/core/provenance.py`; its behavior is covered by `tests/test_core.py` and related provenance tests. Geometry facts are also explained in `docs/RUN_NOW.md`; the interface and measured seam claims appear in `docs/HALO_READINESS.md`. At build time the extraction tool records the source file’s SHA-256 and inclusive line range in the PDF header. This lets readers compare the printed listing with current source and notice when it has changed. The diagram is an architectural summary, not a measured workflow trace. These references are an evidence index, not a claim that every source has the same authority: specifications state requirements, implementation files show current code, and result artifacts describe executed checks.

## Further reading

Read `docs/spec_digest.md` for the compact pilot and provenance invariants. Then consult the relevant pages of the [Master Technical Reference](../specs/FarmDigitalTwin_Master_Technical_Reference.pdf) for scientific formulations, the [V2 Prompt Series](../specs/FarmTwin_V2_Prompt_Series.pdf) for contracts and acceptance criteria, [Build Your Own Farm Brain](../specs/Build_Your_Own_Farm_Brain.pdf) for experiment design, and the [HALO specification](../specs/HALO_Technical_Model_Specification.pdf) for the intentionally unimplemented inference architecture. The repository path map is a useful index, but each claim in a later chapter is checked against the named source file or result artifact. A useful reading order is to inspect the map, then the digest sections that match the chapter, then the named code and tests; return to a PDF section when the digest omits a boundary condition or derivation. This sequence gives you a navigable overview without treating the summary as a substitute for the source. It also makes disagreements visible: if a result file contradicts an older status paragraph, reconcile the dated execution evidence before repeating either claim.
