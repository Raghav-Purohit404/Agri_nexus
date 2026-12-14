"""Regenerate the source-grounded Chapter 20 HALO signature/coding guide.

The source tree is read only. Signatures and docstrings are extracted through
the same AST collector used by the freshness check; generated text is kept in
docs/book/chapters/20_halo_file_by_file.md.
"""
from __future__ import annotations

import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.book_halo_sigs import collect  # noqa: E402

OUT = ROOT / "docs/book/chapters/20_halo_file_by_file.md"

MILESTONE = {
    "__init__.py": "shared package", "plotpure/__init__.py": "M6", "sim/__init__.py": "M0",
    "prior.py": "M0", "context.py": "M0", "obs_process.py": "M0",
    "sim/aquacrop_wrapper.py": "M0", "poc_baseline.py": "M1", "diagnostics.py": "M1",
    "tokenizer.py": "M2", "encoder.py": "M2", "flows.py": "M2", "train.py": "M2",
    "hierarchy.py": "M3", "discrepancy.py": "M4", "sim/external_audit.py": "M4",
    "design.py": "M5", "plotpure/geometry.py": "M6", "plotpure/synth_mixtures.py": "M6",
    "plotpure/temporal_prior.py": "M6", "plotpure/unmixing.py": "M6", "plotpure/operator.py": "M6",
    "plotpure/baseline_naive.py": "M6", "infer.py": "M7", "registry.py": "M7",
    "types.py": "M0", "config.py": "M0", "interfaces.py": "M0",
}

PURPOSE = {
    "__init__.py": "Marks the HALO package and exposes its package boundary. It currently declares no callable API; importing the package must remain free of heavy optional side effects.",
    "plotpure/__init__.py": "Marks the PlotPure subpackage. The initializer currently declares no callable API; processing remains in focused geometry, mixture, temporal, unmixing, operator, and baseline modules.",
    "sim/__init__.py": "Marks the simulation adapter subpackage. The initializer currently declares no callable API; optional external simulators remain behind explicit process boundaries.",
    "types.py": "Defines the typed observation and posterior records shared across the package. It is the boundary where values, uncertainty, modalities, times, and provenance acquire stable meanings; downstream code should not re-infer those meanings from array position.",
    "config.py": "Collects architecture, prior, simulation, masking, and training choices in a validated configuration object. Treat it as an experiment manifest: changing a field can change the statistical procedure and therefore belongs in a hashed, versioned run record.",
    "interfaces.py": "Defines protocol seams between HALO and the existing simulator, observation store, emulator, and promotion gate. These interfaces let the inference implementation depend on contracts rather than concrete infrastructure while preserving the authority of existing tested services.",
    "prior.py": "Owns parameter support, transformations, hierarchical prior draws, and deterministic prior hashing. The module sits before simulation and determines what scientific worlds the simulator is asked to represent.",
    "context.py": "Samples static environmental context and season-preserving weather forcing, then normalizes context features. It bridges regional and plot evidence to simulation while keeping weather chronology intact.",
    "obs_process.py": "Defines the observation schedule and the measurement process that turns latent simulator output into sparse, noisy evidence. This layer is essential because inference must condition on the process that generated observations, not on idealized latent states.",
    "sim/aquacrop_wrapper.py": "Adapts the pinned crop simulator to HALO's batch-generation contracts. It must preserve reproducible inputs and explicit simulator identity and report failures rather than quietly substituting another crop engine.",
    "poc_baseline.py": "Reproduces the compact proof-of-concept workflow and evaluates it across generated observation sets. Its role is a baseline for later milestones, not proof of field validity or a replacement for the main crop engine.",
    "diagnostics.py": "Implements posterior calibration, coverage, classifier two-sample, and amortization diagnostics. Each statistic answers a different question; a single aggregate score cannot certify a posterior.",
    "tokenizer.py": "Maps typed, asynchronous observations into model tokens and masks. It must preserve modality, uncertainty, time, and provenance semantics while making padding and intentionally dropped evidence explicit.",
    "encoder.py": "Maps variable-sized observation and context sets into fixed-dimensional representations using attention, inducing points, pooling, and context modulation. Its tensor axes and mask contracts must be stated and tested at every boundary.",
    "flows.py": "Provides conditional density heads for spline normalizing flows and flow matching. These heads define the learned posterior representation and must return correctly normalized log densities and samples within parameter support.",
    "train.py": "Coordinates training phases, masking, optimization, validation diagnostics, and checkpoint writing. It must separate training and evaluation data and make all stochastic choices reproducible.",
    "hierarchy.py": "Connects global hyperparameter distributions with local plot-level parameter distributions and partial pooling. Hierarchy is a statistical assumption about exchangeability, not just a neural-network layer.",
    "discrepancy.py": "Represents simulator discrepancy, typicality checks, conformal intervals, and cross-simulator audits. It must expose model mismatch and supported-domain limits rather than hide them in a more confident posterior.",
    "sim/external_audit.py": "Provides subprocess or container boundaries for independently configured crop-model audits and parses their outputs. Restricted or unavailable software stays out of the in-process runtime and must be reported as unavailable.",
    "design.py": "Ranks candidate measurements using expected information gain, expected value of sample information, and identifiability alerts. Feasibility and decision value must be included; information gain alone does not justify an impractical measurement.",
    "plotpure/geometry.py": "Maps plot geometry to pixel footprints and point-spread weights. Geometry and coordinate reference systems must be explicit because a small plot can occupy only a fraction of a satellite pixel.",
    "plotpure/synth_mixtures.py": "Creates controlled mixed-pixel cases for testing unmixing behavior. Synthetic mixtures support unit and robustness tests but are not satellite observations or evidence of field accuracy.",
    "plotpure/temporal_prior.py": "Represents crop-cover trajectories over time with an encoder/decoder prior. Temporal smoothness and seasonal structure are assumptions that require separate validation against real sequences.",
    "plotpure/unmixing.py": "Maps mixed spectral pixels into plot-level cover estimates and a training objective. It must retain uncertainty and account for spatial mixing, mixed backgrounds, and sub-pixel support.",
    "plotpure/operator.py": "Combines geometric weights, spectral indices, and unmixing outputs into plot-level vegetation observations for downstream inference. Its pure-pixel and uncertainty behavior must remain explicit.",
    "plotpure/baseline_naive.py": "Provides transparent naive baselines and a figure-reproduction check against the cited source protocol. A baseline is valuable precisely because it makes the contribution of a more complex method measurable.",
    "infer.py": "Assembles online posterior inference from registered artifacts, current evidence, context, and the selected backend. It must reject unsupported inputs and return provenance-rich results rather than produce unsupported point advice.",
    "registry.py": "Packages model artifacts and transfers candidates to the existing promotion gate. Packaging is not promotion: approval depends on independent evaluation and recorded evidence.",
}


def clean(value: object) -> str:
    return str(value).strip().replace("\r", "")


def signature(item: dict[str, object]) -> str:
    params = []
    for p in item["parameters"]:  # type: ignore[union-attr]
        value = f"{p['name']}: {p['annotation']}"  # type: ignore[index]
        if p["default"]:  # type: ignore[index]
            value += f" = {p['default']}"  # type: ignore[index]
        params.append(value)
    return f"{item['name']}({', '.join(params)}) -> {item['return']}"


def fields(doc: str) -> dict[str, str]:
    result: dict[str, list[str]] = {}
    current = "Overview"
    for line in doc.splitlines():
        if line.rstrip().endswith(":") and line.split(":", 1)[0].strip().isupper():
            current = line.split(":", 1)[0].strip()
            result.setdefault(current, [])
        else:
            result.setdefault(current, []).append(line.rstrip())
    return {k: "\n".join(v).strip() for k, v in result.items()}


def guide(item: dict[str, object], module: str) -> str:
    doc = clean(item["docstring"])
    parts = fields(doc)
    purpose = parts.get("PURPOSE", "This function's detailed algorithm is not described in its AST docstring; consult the module contract and referenced specification before implementing it.")
    equations = parts.get("EQUATIONS", "No equation is recorded in this function docstring. Do not infer a formula from the function name; consult the specification and add a cited equation before implementation.")
    if "NEEDS_SPEC_LOOKUP" in equations:
        equations = "The source stub explicitly flags this formulation for specification lookup; do not implement it until resolved against the cited technical reference. Source note: " + equations.replace("NEEDS_SPEC_LOOKUP:", "").strip()
    steps = parts.get("STEPS", "The source stub does not enumerate algorithm steps. Derive them from the named specification, then add tests for each step before writing the implementation.")
    config = parts.get("CONFIG", "No configuration key is stated in this function docstring. Do not add hidden module-level defaults.")
    test = parts.get("TEST", "No test path is stated in this function docstring. A focused contract test must be specified before implementation.")
    status = "Currently a NotImplementedError stub." if item["stub"] else "Currently present as a non-stub helper; inspect its body before changing behavior."
    return f"""
**Coding guide — `{item['name']}` (source line {item['line']}; {status}).** Contract: {purpose} Equation: {equations} Inputs and outputs use the exact AST signature in the function table; additional shapes or units are specified only if the source docstring says so. Never infer an unstated shape from a variable name.

Implement `{item['name']}` according to its recorded sequence: {steps} Make each meaningful intermediate testable; use an explicit random generator when sampling; validate support and dimensions at the boundary. Configuration: {config} Tests named by the stub: {test}. Add a focused contract test and negative cases for the stated constraints. For stochastic behavior, test reproducibility and an ensemble property across independent draws rather than one guessed sample.

Hints: (1) identify the inputs that represent observations, state, and randomness; (2) use the recorded equation or resolve it from the named spec before coding; (3) ILLUSTRATIVE outline: `validate inputs; compute the documented intermediates; check invariants; return the typed result`. Definition of done: `{item['name']}` no longer raises `NotImplementedError`, has documented units/provenance and boundary tests, and passes a milestone integration test. The {MILESTONE.get(module.removeprefix('farm_twin/halo/'), 'owning milestone')} toy lab teaches only a generic contract. A frequent failure is to confuse synthetic correctness with agricultural validation.
"""


def render() -> str:
    entries = collect()
    grouped: dict[str, list[dict[str, object]]] = defaultdict(list)
    for item in entries:
        grouped[str(item["module"])].append(item)
    for path in sorted((ROOT / "farm_twin/halo").rglob("*.py")):
        grouped.setdefault(path.relative_to(ROOT).as_posix(), [])
    milestones = [f"| {m} | {mods} | Depends on prior milestone and its gates | complete all listed function and integration tests before advancing |" for m, mods in [
        ("M0", "types, config, interfaces, prior, context, obs_process, simulator wrapper"),
        ("M1", "PoC baseline, diagnostics"), ("M2", "tokenizer, encoder, flows, train"),
        ("M3", "hierarchy"), ("M4", "discrepancy, external audits"),
        ("M5", "design"), ("M6", "PlotPure geometry, mixtures, priors, unmixing, operator, baselines"),
        ("M7", "online inference, registry"),
    ]]
    out = ["""# 20 — HALO file by file: a coding guide

## What you will learn

This chapter is a source-grounded implementation map for the HALO skeleton. It explains where each module belongs, how its contracts connect to the rest of the repository, and how to turn each stub into a tested implementation without confusing a complete-looking interface with working science. The current signature counts are inserted from the AST inventory when generated, so a changed skeleton is visible. The HALO source tree is read only for this book task. The generic labs remain under `docs/book/labs/` and none is copied into HALO. The chapter is a coding guide, not a claim of readiness; educational examples are not production imports. Its primary use is to help a future implementer turn a high-level model specification into small numerical contracts, reproducible code, and integration gates. A reader should finish able to locate an obligation in the skeleton and identify what evidence would be needed before claiming it is complete.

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
"""]
    out.extend(milestones)
    out.append("\nThe interface and configuration modules are prerequisites shared by all later stages. The milestone labels in the checklist are the authoritative build order; the remaining path dependencies are captured by import relationships and the `READS` notes in each function docstring. Each milestone should be executed only after its previous gate is met. M5 and M6 are parallel research branches, while M7 depends on tested results from both rather than merely on their files being present.\n")
    out.append("## Dependency graph\n\n```text path=docs/book/chapters/20_halo_file_by_file.md illustrative\nM0 prior/context/weather/observation process/simulator\n  -> M1 baseline and diagnostics\n  -> M2 tokenizer / set encoder / posterior heads / training\n  -> M3 hierarchy -> M4 discrepancy, typicality, conformal and audit\n  -> M5 measurement design -----------------------+\n  -> M6 PlotPure sub-pixel operator --------------+-> M7 online inference and registry\n```\n\nThe graph is a conceptual rendering of the repository checklist, not a statement that these modules currently run. HALO internal functions remain stubs. The arrows express data and acceptance dependencies; they do not imply that every later module imports every earlier module directly. M5 and M6 are separate research tracks with different data and failure modes, converging only downstream where provenance and uncertainty can be preserved together. For example, plot-level cover may become one observation modality for inference, but its pixel mixture model, spatial support, and observation uncertainty remain distinct from the crop simulator's latent state. A connected pipeline must carry those distinct meanings through interfaces instead of coercing them into an unlabeled shared vector.\n")
    for module, functions in grouped.items():
        rel = module.removeprefix("farm_twin/halo/")
        out.append(f"## 20.2 farm_twin/halo/{rel} — {MILESTONE.get(rel, 'shared contract')}\n\n{PURPOSE.get(rel, 'This module is part of the HALO implementation roadmap. Its function-level contracts and dependencies are shown below; consult the technical specification before implementing any unstated behavior.')}\n\nFor {rel}, the AST record is authoritative for public names, annotations, defaults, and return types. Its docstrings supply algorithms where specified. This source-aware treatment intentionally distinguishes documented details from unresolved contracts: if an input shape, physical unit, configuration field, or validation threshold is omitted, it is not inferred from the name. Confirm that detail from the relevant specification and add it to the interface and tests before implementation.\n")
        out.append("| Function or method | Exact extracted signature | Stub status | Contract summary | Source line |\n|---|---|---|---|---:|\n")
        if not functions:
            out.append("| — | No callable definitions | package marker | This file declares no function contract. | — |\n")
        for item in functions:
            status = "stub" if item["stub"] else "implemented helper"
            purpose = fields(clean(item["docstring"])).get("PURPOSE", "Contract summary not recorded in this callable's docstring.")
            out.append(f"| `{item['name']}` | `{signature(item)}` | {status} | {purpose.replace('|', '/')} | {item['line']} |\n")
        for item in functions:
            if item["stub"]:
                out.append(guide(item, module))
            else:
                out.append(f"\n**Implemented helper `{item['name']}`.** This callable is not flagged as a `NotImplementedError` stub by the AST check. Its exact current signature is in the table; preserve its behavior and add a focused regression test before any change. This status is a source inspection result, not scientific validation.\n")
        if not functions:
            out.append("\nNo callable is declared in this package initializer. Keep imports side-effect-light and preserve the module boundary.\n")
        out.append(f"\n**File-level definition of done.** All functions meet their individual gates; public module contracts have integration tests; parameter and model artifacts record versions and hashes; seeded runs are reproducible; failures are visible to callers; and scientific validation is reported separately from unit-test status.\n")
    out.append("## 20.3 Milestone checkpoints and failure triage\n\nThe checklist gates are research acceptance criteria, not current results. Tests must be built before the implementation and must fail on a deliberate broken variant. Thresholds for posterior diagnostics should be preregistered from the simulator and sample size rather than selected after inspecting results.\n\n")
    out.append("| Milestone | Minimum measurable checkpoint | First triage question |\n|---|---|---|\n")
    for row in [
        ("M0", "Prior support, seeded weather/observation generation, and pinned simulator output reproduce their fixtures.", "Do inputs and parameter transforms match the declared units and support?"),
        ("M1", "Baseline runs end to end; SBC, TARP, C2ST, and amortization metrics are independently tested.", "Is failure due to model calibration, too few simulations, or implementation error?"),
        ("M2", "Token masks, permutation contracts, log density, sampling, and held-out SBC are checked at each masking regime.", "Are axes, log-Jacobians, masks, or training/evaluation splits wrong?"),
        ("M3", "Global and local posterior shapes and loss terms are verified against a toy hierarchy and analytic cases.", "Is shrinkage caused by the intended shared prior or accidental parameter tying?"),
        ("M4", "Injected bias, timing shift, and scale discrepancy are detectable; intervals are season-block calibrated.", "Does typicality reject unsupported evidence, and are intervals still calibrated?"),
        ("M5", "Greedy design ranks candidates reproducibly and agrees with an enumerated toy design optimum.", "Are costs, feasibility, posterior draws, and utility defined consistently?"),
        ("M6", "Geometry and mixture conservation tests pass; cover uncertainty responds to mixed-pixel support.", "Are CRS, PSF weights, mixture endmembers, or pure-pixel assumptions wrong?"),
        ("M7", "Versioned artifacts load through the chosen backend and the promotion gate can reject unsupported candidates.", "Is the candidate being served before independent approval or outside its trained range?"),
    ]:
        out.append(f"| {row[0]} | {row[1]} | {row[2]} |\n")
    out.append("\nA general triage order is: verify input hashes and schema; verify dimensions and units; reproduce a small hand-checkable case; test random-number determinism; compare the first intermediate that diverges; then inspect training/validation separation. Do not address a calibration failure by widening a tolerance. If a result fails on held-out evidence but passes on training simulations, report the limitation and block promotion. If a subprocess model is unavailable, keep its audit state explicitly NOT RUN.\n")
    out.append("## 20.4 Integration with the rest of the repository\n\n`farm_twin/halo/interfaces.py` is the contract bridge to the existing simulator, emulator, observation store, and promotion gate. The source signature table above records those protocols exactly. The adapter must preserve the existing distinction between reference and experimental engines; it must use the `ObservationStore` seam described in `docs/HALO_READINESS.md`; it must honor the emulator's `in_range` guard; and it must hand a candidate to the promotion gate without directly promoting it. Current source-grounded integration status and measurements are in `docs/HALO_READINESS.md`, `docs/benchmarks/`, and the relevant tests. Those records describe external seams only and do not establish a working HALO model.\n\nThe simulator wrapper in `sim/aquacrop_wrapper.py` is not permission to rewrite AquaCrop. Its results must be traceable to pinned inputs, model code, weather, parameters, and seeds. The external audit runner is a separate process boundary and can remain unavailable when the executable or licence is unavailable. PlotPure inputs must preserve exact plot geometry, coordinate reference system, pixel support, and uncertainty; the approximate 10 m pixel size does not turn sub-pixel plot cover into a direct plot measurement.\n")
    out.append("## 20.5 Labs 20.M0–20.M7\n\nThe milestone labs use deliberately small generic examples. Every lab has an exact toy function signature, starter, tests, graded hints, and an ignored private reference and mutant. The lab contract is not the HALO signature.\n\n")
    for m, title, lab in [
        ("M0", "Prior sampler and noisy observation process", "lab20_m0_prior_observation"),
        ("M1", "Fixed-summary posterior estimator and SBC", "lab20_m1_summary_npe_sbc"),
        ("M2", "Set encoder feeding a conditional affine flow", "lab20_m2_set_encoder_flow"),
        ("M3", "Two-level hierarchical pooling", "lab20_m3_hierarchy"),
        ("M4", "Discrepancy injection and typicality", "lab20_m4_discrepancy"),
        ("M5", "Greedy expected information gain", "lab20_m5_greedy_eig"),
        ("M6", "Non-negative mixed-pixel unmixing", "lab20_m6_nnls_unmixing"),
        ("M7", "Integration harness and protocols", "lab20_m7_integration_harness"),
    ]:
        out.append(f"**Lab 20.{m} — {title}.** Its complete task appears in `docs/book/labs/{lab}/README.md` immediately after this chapter section. The guide specifies the learner signature, shapes, implementation steps, progressive hints, Windows command, expected behavior, edge cases, extension tasks, and conceptual HALO link. The exercise uses generic seeded inputs only. The checker also tries a deliberately faulty implementation so that import success alone cannot be mistaken for meaningful tests.\n\n")
    out.append("## Common mistakes\n\nTreating the milestone checklist as proof that the code works is the central project-specific mistake. The list is a plan, and the status in this checkout remains stub until tests and implementation evidence say otherwise. Do not let an AST-derived signature masquerade as a tensor-shape specification when the docstring does not state shapes. Do not silently map an unavailable field into zero, switch to another crop engine, drop a mask, or promote a model because it produces a narrow posterior. Finally, synthetic tests establish code behavior under synthetic inputs; only independent, appropriately collected field evidence can support claims about real plots.\n\n- Skipping the reference fixture and beginning with a large batch makes numerical mismatches hard to localize.\n- Using one random seed for every independent simulation can create dependent samples and misleading calibration diagnostics.\n- Fitting preprocessing on all seasons leaks information into validation.\n- Applying conformal intervals to randomly split rows violates the intended season-block assumptions.\n- Treating an external audit timeout as a successful comparison hides missing evidence.\n- Treating one mixed satellite pixel as a direct plot measurement ignores spatial support and mixture uncertainty.\n")
    out.append("## Key takeaways\n\nThe implementation guide has a deliberately conservative interpretation: signatures define a software boundary; specification equations define scientific behavior; tests provide executable evidence; and field validation is a separate level. Maintain that separation as the project grows.\n\n- HALO's roadmap is ordered M0 through M7, with explicit branches for design and PlotPure.\n- All signatures and available stub docstrings are extracted from AST, not retyped.\n- A function may have arguments but still lack sufficient shape or unit documentation.\n- Diagnostics answer distinct questions and require held-out, season-aware designs.\n- Experimental-discrepancy and sub-pixel models must preserve uncertainty and visible limitations.\n- Artifact registration and promotion are separate decisions.\n- The repository currently has a HALO skeleton, not a validated operational inference engine.\n")
    out.append("The inventory is also a review checklist: a future pull request can compare changed contracts with their callers and tests before a model is wired into inference. A count of completed unit tests should never be substituted for a scientific validation claim, and missing inputs should remain explicitly unavailable rather than represented as plausible-looking numbers.\n")
    out.append("## Study questions\n\n1. Why must a signature table be generated from AST rather than manually copied?\n2. What evidence is needed before advancing from M0 to M1?\n3. Explain the difference between an interface protocol and a working scientific model.\n4. Why must the tokenizer preserve provenance and masks?\n5. Which tests can reveal a missing flow log-determinant?\n6. Why does passing SBC under a simulator not validate that simulator?\n7. How can conformal intervals become invalid under random row splitting?\n8. What does the emulator `in_range` guard protect against?\n9. Why is satellite pixel cover not automatically a plot-level measurement for a sub-pixel plot?\n10. What evidence must be present before an artifact reaches the promotion gate?\n\nAnswers are in Appendix E2. Read Chapter 21 for tuple generation, masking curriculum, and compute limits.\n")
    out.append("## Source notes\n\nSignature inventory comes from `tools/book_halo_sigs.py` over all Python files under `farm_twin/halo/`. Module responsibilities and milestone assignments are taken from `farm_twin/halo/README_HALO.md` and `IMPLEMENTATION_CHECKLIST.md`; measured readiness statements refer to `docs/HALO_READINESS.md`, dated benchmark artifacts, and the test paths named in those sources. The contents of every module were inspected before generating this guide. No HALO source file was modified.\n")
    out.append("A source line is a navigation aid and may shift as the code evolves; the generated signature is the more durable contract key. Function bodies and imported types should still be inspected directly at review time. The chapter's technical claims intentionally defer to versioned specifications, tested implementation evidence, and the recorded limitations rather than treating the plan as completed work.\n")
    out.append("Where an external tool or data source is not configured, that stage should retain its explicit unavailable status. A stub's existence is useful planning information, but it does not authorize a fallback model or an unreported synthetic replacement.\n")
    # Keep published counts coupled to the live AST inventory.
    rendered = "\n".join(out)
    rendered = rendered.replace("The current signature counts are inserted from the AST inventory when generated, so a changed skeleton is visible.", f"The AST inventory contains {len(entries)} callable signatures, of which {sum(bool(x['stub']) for x in entries)} are marked as stubs, so a changed skeleton is visible.")
    return rendered


if __name__ == "__main__":
    OUT.write_text(render(), encoding="utf-8")
    print(f"Wrote {OUT.relative_to(ROOT)} from {len(collect())} AST signatures")
