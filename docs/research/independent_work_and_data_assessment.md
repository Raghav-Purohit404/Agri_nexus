# Independently actionable work and public data assessment

Prepared 2026-12-22. Percentages below estimate the share of each remaining
workstream that can be completed independently with repository access and
public information. They are planning estimates, not project-completion scores
or scientific-validity claims. HALO is excluded from the aggregate because the
project instructions reserve its internals for the developer.

## India-wide public data acquired

`tools/fetch_public_training_data.py` downloads and records provenance for a
NASA POWER daily weather series and a normalized Government of India district
crop-statistics mirror. The checked-in artifacts are under
`data/public_training/`. The data-integrity tests verify row counts, date
coverage, missing values, and hashes.

The NASA archive currently contains one 16,071-day reference-point series from 1981 through 2024. It is an ingestion fixture, not national coverage. Its 1,095 shortwave-radiation values for 1981–1983 are missing and remain null. NASA POWER is gridded regional meteorology, not a local station or plot measurement. The downloader should accept user-provided plot or district coordinates before it is used for India-wide weather training. The service documents daily data and its temporal options at the
[NASA POWER daily API documentation](https://power.larc.nasa.gov/docs/services/api/temporal/daily/).

The crop archive has 345,375 district/crop/season records across India. It can support district- and state-level exploratory baselines, with years blocked across districts to avoid temporal leakage. The local archive was downloaded from a normalized third-party mirror and must be reconciled against the official
[Government of India OGD catalog](https://data.gov.in/catalog/district-wise-season-wise-crop-production-statistics-0)
before publication as authoritative evidence. The mirror is described at
[IndiaSets](https://indiasets.org/datasets/ds_ogd_india_district_crop_apy/).
District yields are not plot observations. This sample can support ingestion
checks and a small season-blocked exploratory baseline, not the project’s
hundreds-of-plot-seasons model-promotion gate.

## Estimated independent share by remaining workstream

| Workstream | Estimated share doable independently | What can be done | What still blocks completion |
|---|---:|---|---|
| Public data acquisition and reproducible ingestion | 85% | Fetch available open weather and regional crop data, normalize safely, preserve missing values, hash inputs, test provenance, add adapters | Reconcile mirror with publisher, clarify source variable semantics, secure missing private/partner records, and verify any new dataset terms |
| India-wide crop/weather baseline | 70% | Implement season-blocked descriptive and baseline analyses, compare simple models, document uncertainty and leakage controls | Aggregated district yields do not supply plot-level seasons, cultivar/management records, or field outcomes. Promotion and pilot claims remain blocked |
| FT01 flowering warning | 50% | Build model plumbing, data contracts, baselines, issue-time feature checks, and exploratory image workflow | Jodhpur flowering labels, local cultivar photos, archived forecasts, and grower response timing are absent |
| FT02 irrigation scheduling/replay | 65% | Implement controller software, replay mechanics, synthetic stress tests, and weather-driven scenario analysis | Metered plot irrigation, soil moisture, channel retention, pump/outage logs, and field-season validation |
| FT03 produce settlement | 70% | Implement settlement and optimization logic, synthetic tests, uncertainty reporting, and public market-data ingestion where accessible | Consented audited transactions, actual fees/transport/credit terms, market timing, and independent outcome evaluation |
| FT04 stress-search and comparisons | 70% | Implement independent non-HALO stress-search code, budget accounting, classical baselines, and synthetic benchmarks | Independent matched evaluation, accepted real workloads, and evidence supporting any real-world benefit claim |
| Field scientific validation | 10% | Prepare protocols, schemas, QC rules, and analysis code; provide regional context from public data | Surveyed plot boundaries, lab soil samples, local weather, measured harvests and irrigation across seasons, and expert review |
| Production operations and governance | 35% | Improve deployment configuration, role checks, testable retention/export workflows, health checks, and runbooks | Owner-selected identity/secrets/retention/backup policy, production credentials, monitoring service, and security sign-off |
| HALO internals M0–M7 | 0% | No implementation included | Explicit project rule R16 reserves all HALO internals for the developer |

The rough combined estimate is **about 60–70% of remaining non-HALO
implementation and public-data-preparation work**. It is much lower for
evidence-dependent scientific validation, roughly **0–15%**, and **0% for
HALO internals**. There is no meaningful single percentage for the entire
project because code, evidence, operational choices, and the reserved HALO
scope have different denominators.

## Safe next work that can proceed independently

1. Validate the public APY mirror against the publisher’s resource and record
   any mapping or unit differences without changing source values silently.
2. Add an explicitly exploratory India-wide district baseline with years blocked across districts, fold-local preprocessing and a historical-mean comparator. Do not label
   the model plot-level or promote it.
3. Build only baseline and replay tooling for FT01–FT04 until independent
   labels and field outcome data arrive.
4. Add missing-data and distribution-shift reporting so the public regional
   series cannot be mistaken for plot evidence.
5. Keep deployment settings configurable and leave production decisions to
   the project owner.

## Verification performed for this addition

The focused data tests and lint checks were run after adding the local archive
checks. Their current result is recorded in the accompanying task response.
Previously reported full-suite results are historical and are not claimed as
a fresh run for this data addition.

