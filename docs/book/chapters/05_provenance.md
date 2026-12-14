# 05 — Evidence is part of every value

## What you will learn

This chapter explains how a number enters the twin, how it can be transformed, and how its origin remains visible after it reaches a model. You will distinguish a direct measurement from an imported observation, an estimate, a model prediction, and missing data. You will learn why `None` is not zero, how uncertainty and parent identifiers support lineage, what a review step contributes to document parsing, and why a provider cache is part of reproducibility rather than merely a performance optimization. The chapter also shows how data quality differs from scientific validation: a syntactically clean weather file may still be unsuitable for calibration, and a laboratory result can still have method and unit limits. By the end, you will be able to inspect a `Quantified` value and ask whether it is safe to use for a particular calculation, not just whether it exists.

These distinctions become operational when an irrigation tool decides whether to proceed. A measured water test, an imported forecast, an estimated storage capacity, and a predicted depletion series carry different strengths and limitations. You will practice choosing a rule that fits the action rather than using the same blanket threshold for every value.

## Prerequisites

Read Chapters 1 and 2. You should be comfortable with Python `None`, JSON, timestamps, and the idea that a derived value has inputs. No database expertise is required. This chapter uses a small amount of probabilistic language: an uncertainty interval or standard deviation describes incomplete knowledge, not measurement error alone. When a data source has limited spatial or temporal resolution, that limitation can dominate a precise-looking numeric field. Keep the five provenance classes in view and resist converting them into a simple trusted/untrusted boolean. Different downstream tasks require different evidence standards.

The point is not to make every data record complicated. It is to retain enough context for someone else to decide whether the value can support a calculation, recommendation, calibration, or evaluation. A short, explicit lineage is usually more useful than a long free-text note that is never checked by the code. As you read, distinguish identity metadata such as a dataset ID from provenance class and from a quality flag. They answer related but different questions, and keeping them separate makes validation rules more precise.

## Labs in this chapter

There is no catalogue programming lab. Inspect `farm_twin/core/provenance.py` and trace how its constructors create values. Then open the document-review service and follow an OCR candidate from extraction to user confirmation. Write down which status field prevents an unreviewed candidate from being treated as measured. Finally, inspect a weather-provider fixture and locate its raw response, request identity, canonical units, quality flags, and retrieval time. A one-page data lineage sketch should show every transformation from source document or provider response to model input, including unit conversion and any missing-value mapping. This exercise gives a reviewer enough context to detect a provenance upgrade, a lost uncertainty, or a hidden conversion.

Keep the exercise synthetic and label every made-up number as synthetic in the filename and notes. The goal is to test contracts and review workflow, not to create a realistic soil dataset. If your trace finds a route that bypasses the review state, record the path and its test as an issue rather than silently modifying unrelated application code during this reading exercise.

## Chapter in brief

Every scientific input is both a value and a claim about how that value is known. The project represents that claim with a provenance source, method, dataset ID, timestamps, uncertainty, parent IDs, model and parameter versions, and quality flags. Observations are kept separate from estimates and model predictions in storage. Missing values remain null; crop file `-9.0` and NASA POWER `-999` are sentinels that must be normalized at the boundary, never treated as physical values. OCR candidates are low confidence and await confirmation. Provider responses need raw-data hashes, request metadata, unit normalization, and explicit partial-data handling. Provenance does not guarantee truth, but without provenance the team cannot assess or reproduce a claim.

A run is reproducible only when its data lineage is stable enough to reconstruct. The source category, raw-data identity, transformation, parameter version, and timestamp together explain what the number means at the model boundary. This record also makes it possible to detect leakage between observed targets and model-derived features.

## Five different evidence categories

`MEASURED` means a value came from an instrument, laboratory, or direct observation under an identified method. It can still be biased, noisy, or poorly located, so measurement status is not a synonym for perfect truth. `IMPORTED` means an observation or record came from a named external source or uploaded dataset. Its content may be a measurement made elsewhere, but the local application did not make that measurement. `ESTIMATED` means a method derived a value from other values or assumptions; the method, parent records, and uncertainty are required. `MODEL_PREDICTED` means a named model and parameter set produced an output. It must remain distinct from observed outcomes. `MISSING` means there is no usable value for the requested variable and unit.

The classification answers a provenance question, not every quality question. A stale imported weather series remains imported but should carry a stale flag. A lab measurement with an unclear extraction method remains measured but may be unsuitable for a particular nutrient model. A satellite product is imported and may represent a mixed pixel rather than a plot-level measurement. An estimate can be useful for sensitivity analysis while being inappropriate for a calibration target. The downstream consumer should state what quality level it needs rather than assume the source label alone is enough.

A missing rainfall day is not a dry day. A missing soil conductivity is not a conductivity of zero. Replacing missing with zero changes physical meaning: it asserts a known absence rather than unknown evidence. That distinction can create false water-balance closure, an artificial low-salinity profile, or an incorrect fertilizer plan. If a model cannot operate without a field, it should raise a missing-data error or explicitly invoke a documented estimation path. The estimate must have its own provenance and uncertainty; it cannot inherit the authority of unrelated measured inputs.

## The provenance graph

A derived value can be represented as a directed acyclic graph. Consider an estimated field capacity generated by a pedotransfer function from measured texture and organic carbon. The new value should retain a method identifier, model or equation version, uncertainty, and parent IDs for both source values. A prediction can then refer to that estimate, weather forcing, crop parameter set, and management record. If one parent changes, the output can be recomputed and the lineage remains inspectable.

A flat list of source names is insufficient for complex derivations. Parent IDs let the system distinguish two estimates that use different measurements or transformations. Retrieval time and observation time also differ: a weather provider may return historical values years after the weather occurred. A timestamp without its meaning is ambiguous. Quality flags can mark unit conversion, gap filling, staleness, clipping, or other transformations without changing the provenance category.

This graph is useful for calibration and evaluation. A prediction should not be compared to a target that was calculated from the same prediction. An estimated soil value should not silently enter a training table as though it were lab measured. A satellite observation may be valid for a field-zone model but not an individual sub-pixel plot. Provenance enables the application to enforce such policies instead of relying on users to remember every data limitation.

## Units and boundary conversion

The scientific engine uses canonical units: millimetres, millimetres per day, metres, cubic metres per cubic metre, degrees Celsius, megajoules per square metre per day, square metres, tonnes per hectare, kilograms per hectare, INR, and kilowatt-hours. External data frequently arrive in other units or conventions. Convert at the boundary, preserve the raw source, and attach a quality flag that records the conversion. Do not let a user-interface display unit become the engine's internal unit.

A unit conversion is a transformation, not a provenance upgrade. Converting inches to millimetres does not make an imported value measured by this project. Likewise, filling a short gap by interpolation creates estimated data even if the surrounding points are measured. The source series should remain available so that reviewers can see which rows were observed and which were filled. If a provider sends a sentinel such as `-999`, the ingestion adapter maps it to missing before arithmetic and records the source convention. If a crop file uses `-9.0` to mean “derive at runtime,” normalize that to `None` in the parameter parser and let a documented derivation rule compute a value.

## Import, review, and confirmation

A document parser should not write extracted numbers directly into the measured-observation table. The safe flow is: store the source file and hash; parse category-specific fields; preserve page, label, and raw text; validate candidate units and ranges; assign confidence and extraction method; present candidates for human review; and only after confirmation create accepted records with imported or measured provenance appropriate to their source. OCR errors are common in decimal points, units, dates, and column alignment. Low confidence must trigger review, not automatic acceptance.

The project document-review module explicitly caps OCR candidate confidence at 0.35 and marks candidates as needing review. A human confirmation records who confirmed the candidate, when, and what was changed. This confirms an interpretation of the uploaded source; it does not turn the laboratory result into a physical measurement performed by the software. For example, a soil laboratory report can be an imported record of a measured lab result. The report and method remain part of its evidence chain.

Data quality checks should report both fatal and reviewable issues. Wrong units, impossible dates, malformed geometry, duplicate keys, and invalid ranges may block import. Missing optional humidity may be accepted with a flag if a specific ET0 fallback is allowed. A review UI should show the raw source next to its parsed candidate and explain which fields will be persisted. The accepted value should preserve the original source file's identity and the field-level transformation record.

## Provider data and replay

A provider adapter encapsulates remote API behavior: retries, timeout, cache, unit conversion, null handling, attribution, licensing, and spatial or temporal resolution. A provider registry may choose among sources based on configured coverage and user preferences, but selection criteria must be explicit. If a provider is not configured, return an unavailable status; do not fabricate a plausible response. If only some requested variables are returned, preserve missing entries and quality flags rather than rejecting the entire series or filling values without a named method.

Raw response caching supports replay and audit. A request hash identifies the provider and request parameters; the dataset record stores a content hash of the response. That record lets a future run reuse the same external input even if a provider later revises its historical data. Cache TTL controls freshness for operational requests, but scientific reproduction may require pinning the cached dataset ID beyond its normal expiration. The cache must respect provider terms and privacy constraints.

A provider's spatial resolution is important for a plot smaller than a satellite pixel. Attribution and licensing are important for redistribution. `suitable_for_calibration` and `suitable_for_validation` should not default to true merely because an API exists. A provider can supply a useful prior without producing a ground-truth validation dataset. Record those suitability decisions with evidence and revisit them when coverage or methodology changes.

## Exact model contract

The core value type enforces an important invariant: the value is `None` if and only if provenance source is `MISSING`. A model requiring actual evidence can call a helper that accepts only measured or imported values. Estimated constructors require uncertainty; predicted constructors retain model and parameter-set identifiers. A provenance transition must not quietly upgrade an estimate into a measurement.

```python path=farm_twin/core/provenance.py lines=219-230
# exact source excerpt is extracted when the PDF is built
```

The excerpt shows the missing and require-measured boundary in the project implementation. Always read the full function and relevant tests before relying on a small listing. The domain rule applies regardless of whether the caller is an importer, API route, agent, or batch job.

For example, `require_measured` deliberately accepts imported values as well as directly measured values when the operation needs observational evidence, but it does not accept estimates or predictions. That policy is a narrow gate, not a global statement that imported data are always adequate. The caller still needs to verify unit, freshness, spatial support, and suitability for its task.

## Alternatives and trade-offs

| Data policy | Advantage | Risk | When appropriate |
|---|---|---|---|
| Store only final numeric values | Simple tables and queries | Erases method, lineage, uncertainty, and source status | Not suitable for scientific state |
| Keep raw files only | Preserves source for later reprocessing | Hard to query or validate; transformations may be irreproducible | Archival supplement, not the only record |
| Typed values with provenance and parent IDs | Enables review, lineage, and controlled use | More schema and migration complexity | Core farm-twin inputs and outputs |
| Replace missing values with zero | Easy for numerical arrays | Fabricates physical absence and biases balances | Never as a generic missing-data policy |
| Interpolate all gaps automatically | Dense time series | Hides uncertainty and method choice | Only when a named, validated gap-fill method is appropriate |

More metadata does not guarantee good data. It makes limitations visible and provides the basis for deciding whether a record is usable for the intended task.

A hybrid approach can retain original payloads in a dataset registry while exposing normalized typed records for queries and computations. The raw payload supports audit and reprocessing; the normalized view supports predictable downstream contracts. Both layers need access controls and retention policies. Neither should overwrite the other when a provider revises its historical record or an analyst corrects a parser mapping.

## Novelty, limits, and unresolved choices

The project treats provenance as part of the data type, separates observation, estimate, and prediction storage, and tracks parents of derived values. This is a useful foundation for calibration and privacy review. It does not automatically establish correct measurement protocols, parser accuracy, provider fitness, or model validity. A human can confirm a misread document; a provider can return biased data; a hash can prove content identity but not truth.

Some choices require evidence: which lab extraction methods support a soil parameter; how uncertainty should be represented for a given provider; how long raw documents are retained; whether a satellite product is suitable for a particular scale; and which estimation methods are acceptable for operational decisions. Keep these as versioned policy decisions. When evidence is absent, retain `MISSING` or a clearly labeled estimate rather than asserting a value.

These questions belong in explicit decisions and tests because a schema alone cannot settle them. A new provider might improve coverage but reduce consistency with the historical series. A parser upgrade might change decimal recognition and require review of earlier accepted records. A retention policy might require deleting source documents while preserving a minimal audit proof. Record the trade-off and resulting data contract before deploying such a change.

## Build-yourself exercise

Construct three `Quantified` records: a measured water-analysis value, an estimate derived from two parent IDs with a standard-deviation uncertainty, and a missing value with its canonical unit. Confirm that a missing record cannot hold numeric zero and that an estimate cannot omit its uncertainty. Then take a CSV containing an external temperature field in Fahrenheit and sketch the boundary transformation to Celsius. Preserve the raw value, conversion flag, dataset ID, and observation time. Add a deliberately malformed OCR candidate and trace why it remains pending review. Do not persist fabricated farm observations; use clearly labeled synthetic values for this exercise only.

For the synthetic estimate, keep the numeric values isolated in the test and do not add them to golden fixtures or demonstration property data. A good test also checks that the output's method and parent identifiers survive serialization. If the application has a document review workflow available locally, use a throwaway synthetic document and verify that the response clearly indicates pending confirmation before any persistence action occurs.

## Common mistakes

- Treating `MISSING` as numeric zero or as a default physical parameter.
- Promoting an estimated or model-predicted result to measured provenance after review.
- Assuming imported means accurate, local, or fit for calibration.
- Dropping parent IDs when a value is converted or derived.
- Using retrieval time as if it were observation time.
- Accepting OCR extraction without a confidence and confirmation step.
- Gap-filling without recording method and added uncertainty.
- Treating a reproducible data hash as evidence that the data are scientifically valid.

One more subtle failure is to store the raw document hash but discard the page number and nearby label that explain where an extracted field came from. Another is to preserve uncertainty in an API response but omit it from the database row. Review the whole path, from ingestion through serialization and persistence, to ensure the evidence does not disappear at a convenient boundary. An API response can be correct while a background job later drops the dataset ID, so include asynchronous handoffs in this review. Reproducible workflows preserve lineage across every task boundary.

## Key takeaways

- Provenance answers how a value is known; quality flags and uncertainty add detail about its limits.
- Missing is not zero, and null values must survive ingestion and model boundaries.
- Estimates carry a method, parent lineage, and uncertainty; predictions carry model and parameter versions.
- Unit conversions happen at boundaries and never upgrade provenance.
- OCR outputs remain low confidence until a person reviews the source and confirms the interpretation.
- Provider data should be cached, hashed, attributed, and replayable, with explicit unavailable and partial-data states.
- Observation, estimate, and prediction records remain separately queryable.
- A provenance-rich value supports judgment but does not by itself prove the value is true or fit for use.

When reviewing a new model input, ask what the value means, where it came from, how it was transformed, how uncertain it is, and which parent records produced it. Then ask whether the consuming model needs a stronger source class or spatial support than the record provides. These questions turn provenance from documentation into an executable design constraint.

## Study questions

1. How do MEASURED and IMPORTED differ in this project's provenance vocabulary?
2. Why does the `Quantified` type require `None` exactly when source is MISSING?
3. What information should an estimated soil-water parameter retain?
4. Why does unit conversion not change a value's provenance category?
5. What is the safe lifecycle for an OCR-extracted soil report field?
6. What can a raw provider-response hash prove, and what can it not prove?
7. Why may a weather series be suitable for a prior but unsuitable for validation?
8. Give an example where missing-as-zero would violate a physical balance.

Answers are in Appendix E1. Chapter 6 begins the uncertainty volume and formalizes how uncertain inputs propagate into model outputs.

## Source notes

Provenance types and constructors are in `farm_twin/core/provenance.py`; the category definitions and sentinels are summarized in `docs/spec_digest.md`. OCR review behavior is in `farm_twin/data/ingestion/document_review.py`, ingestion checks under `farm_twin/data/ingestion/`, and provider metadata/cache interfaces in `farm_twin/data/providers/base.py`. Tests include `tests/test_core.py`, `tests/test_document_review.py`, and provider fixture tests. This chapter describes current code boundaries and project rules; it does not assert that every external source is configured or every parser has been validated on real pilot documents.

The exercise in this chapter uses synthetic values only; it does not introduce new scientific observations or alter any golden fixture. Provider status and suitability vary by adapter, so verify configuration at runtime. The current source code supplies a foundational lineage model, while retention and detailed source qualification remain decisions that require policy review and real operational context. The examples are intended as a reading aid, not legal guidance on record retention. Consult applicable project policy before processing real personal documents or sharing external datasets.

## Further reading

Read `docs/licence_register.csv` and each provider's current terms before storing or redistributing an external response. Inspect provider fixtures to see which columns can be absent and how nulls are represented. Compare the raw dataset record with the normalized `Quantified` fields. For a real data pipeline, also study data-retention and consent policy, because traceability should not become indefinite retention of a private document without a legitimate purpose. Chapter 6 builds on this lineage to represent parameter and observation uncertainty.

A strong ingestion test suite includes both valid and malformed records, partial provider responses, sentinel conversion, unit conversion, duplicate detection, and review-state transitions. It should assert provenance in the output, not just numeric values. If a fixture is recorded from a network response, store its capture source and license in the repository register so future readers can understand redistribution limits. Keep the captured response stable and the test isolated from the live network; a live provider may change or rate-limit requests. Re-run live checks only when specifically intended and record their date, provider configuration, and result separately from deterministic fixture tests.
