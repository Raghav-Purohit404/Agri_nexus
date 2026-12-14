# Open questions and evidence gaps

The textbook is complete as a rendered edition. These questions are unresolved research or deployment work and are not blockers to publishing the book.

## Real-world scientific evidence

- Which independently measured, multi-season Jodhpur plot records will support calibration and held-out validation of the coupled farm model? The current edition does not claim full-twin field validation.
- Which crop varieties, sowing calendars, management regimes and locally measured parameters are available for crops beyond the wheat golden fixture? Placeholder parameters must remain visibly unverified until sourced.
- What plot-specific soil hydraulic, chemical, nutrient, salinity and carbon measurements are available, with depth, method, uncertainty and sampling dates? Missing properties must remain missing rather than be inferred as facts.
- Which weather, irrigation, yield, fertilizer and sensor histories may be used under documented consent and data-governance rules?
- What co-registered Sentinel imagery and ground-cover observations can validate sub-pixel PlotPure estimates? The included unmixing exercises use synthetic fixtures only.
- What experimental design and independent crop-response data can validate agrivoltaic microclimate and yield effects? Solar geometry and generation tests do not validate crop response.

## Model and integration evidence

- HALO's inference internals remain intentionally unimplemented by project instruction. The chapter is a source-grounded coding guide and its labs are generic teaching contracts, not HALO model results.
- The DSSAT executable and license/deployment decision are external integration prerequisites; no operational run is claimed here.
- Provider credentials, service policies and live data access are deployment-specific. Provider status should be verified before product claims or live use.
- Quantum circuit examples are local toy demonstrations. No quantum hardware job, farm-data generator or quantum advantage result is reported.
- Package versions, provider free tiers, prices and licenses can change; confirm authoritative sources when integrating a dependency or launching a job.

## Editorial verification

- Before a future edition, refresh every time-sensitive provider statement and project measurement against current primary sources and test artifacts.
- Appendix C is generated from the current tree. Rebuild it after source changes and review its descriptions; AST inventory does not establish behavior or maturity.
- The final publishing pass ran the book-specific test suite, 39 lab gates, structure lint and PDF QA. It did not rerun the full application/PostGIS suite, Ruff or mypy; see `BOOK_LEDGER.md`.
