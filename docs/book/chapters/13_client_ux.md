# 13 — Client architecture: a trustworthy farm interface

## What you will learn

The design standard is not that every screen show every internal detail. It is that decision-critical evidence and limits remain discoverable without ambiguity. Progressive disclosure can explain a model version or raw document metadata on demand, while provenance class, uncertainty, and a warning remain visible next to the number they qualify.


This chapter describes the React client as an interaction and visualization layer over Python services. You will design workflows for onboarding a property, reviewing imported documents, drawing plots with an explicit CRS, inspecting model predictions and provenance, comparing scenarios, and approving interventions. The client can validate forms and present maps, but it does not calculate ET0, water balance, crop yield, or optimization results. It must preserve the measured/imported/estimated/predicted/missing distinction and show warnings for unvalidated models. We discuss the sub-pixel challenge for small Rajasthan plots, offline queues, accessibility, localization, privacy, and error recovery. The example request adapter demonstrates token-bearing API calls and response validation without embedding scientific logic. A good interface makes uncertainty and limitations legible at the moment they matter rather than hiding them in a help page.

## Prerequisites

Do not store bearer tokens or sensitive reports in unprotected browser storage. Prefer the authentication design approved for the deployment, set appropriate content security and transport protections, and clear local drafts on logout according to the product’s privacy policy. Offline capability must be balanced with device-loss risk and transparent consent.


Chapter 12 introduced the versioned FastAPI contract. The repository uses React with TypeScript for the client per D5; this does not change the Python-only scientific engine. Generated API types are derived from OpenAPI, and API calls should pass through a shared client boundary. Keep application state separate from durable farm records: a partially completed drawing, upload preview, or unsaved form is not yet a committed observation.

A user may work on a phone with intermittent network connectivity and may have limited familiarity with geospatial coordinates. Interface design should not require the user to understand EPSG identifiers, but the software must retain and display coordinate-system meaning where needed. Default values are not evidence: an empty soil value remains missing until imported, measured, or explicitly estimated.

## Chapter in brief

A trustworthy interface acknowledges uncertainty without requiring the user to decode scientific jargon. Pair a concise label with a short explanation and a path to detail. For example, “estimated from regional data” should identify that it is not a soil measurement and indicate what evidence could replace it. A hidden disclaimer cannot correct a misleading visual treatment.


The client presents state, evidence, and actions while Python services own validation, authorization, science, and persistence. High-value UX includes a clear property/plot hierarchy, document review with OCR confidence and human confirmation, map drawing that stores real coordinates, scenario comparison with synchronized assumptions, and action approval with a durable audit. Every number should show unit, provenance, timestamp, and relevant uncertainty. Small plots may occupy less than one Sentinel-2 pixel, so imagery must be presented as contextual regional evidence rather than a plot-level measurement. Offline workflows must expose queued, synced, failed, and conflict states. Accessibility and Hindi localization are product requirements, not decorative polish.

## Client and API boundary

A component should call a typed service function rather than construct URLs and parse arbitrary JSON itself. The shared adapter adds authentication, sets JSON headers only for JSON bodies, handles multipart uploads correctly, and rejects invalid response shapes. Keep error handling consistent so the UI can distinguish authorization failure, validation feedback, provider unavailability, conflict, and retryable network error.

```typescript path=frontend/src/api/client.ts lines=1-25
// shared API request boundary
```

The adapter is client transport code; it does not implement farm science. A scenario comparison should submit versioned assumptions to the Python API and render the response received. If the response includes a prediction, the UI should label its source and warning metadata. Recomputing a formula in the browser “for a faster preview” risks diverging from the tested scientific implementation and is prohibited by the client/server contract.

OpenAPI-generated types reduce drift but do not replace runtime validation at boundaries. Network responses can be stale, partial, or from an older server. Validate critical shapes before using them, include a schema version where contract migration needs it, and show a useful error rather than rendering an undefined quantity as zero. A loading spinner is not a data value; neither is an empty result synonymous with no risk.

## Property onboarding and document review

Onboarding should ask only for information needed to establish the property and plots. The user can enter crop, soil, and water context, draw or upload plot geometry, and add reports. A document upload must show consent, allowed purpose, retention behavior, and who can access it. The parser returns candidate fields with source page or region, confidence, and provenance. OCR text has low-confidence status and requires confirmation before it changes canonical farm data. The review screen shows the source excerpt beside the proposed value, unit, and correction control.

Soil report, water analysis, and yield history have different schemas and validation rules. Do not present one generic extraction form that silently maps an electrical conductivity value into a soil field or treats a missing yield as zero. Reviewers should confirm each candidate or mark it not applicable. Keep original files and parsed values under the retention policy, with export and deletion flows that explain what the action covers.

Plot lifecycle should make the effect of delete clear. A plot with historical observations or simulations may have dependencies; deletion may archive or de-identify records rather than erase a reproducibility artifact. The UI must call the server’s privacy and retention contract and present its result. Never promise deletion from backups or external providers unless the service can substantiate that behavior.

## Maps and the sub-pixel fact

Drawing a polygon on a map should use the map library’s geographic coordinate output, not infer latitude and longitude from screen pixels. Coordinate transformations are explicit: GeoJSON is generally longitude/latitude in EPSG:4326 at the API edge; the pilot’s local metric operations use EPSG:32643 after a server-side or shared geospatial transform. Keep the original geometry and CRS metadata so area calculations can be audited. A basemap is visual context, not a survey boundary. Provide vertex editing, undo, area display with units, and a warning when geometry is invalid or implausibly small.

The pilot plots are 74.32, 55.74, and 120.77 m², smaller than one nominal 100 m² Sentinel-2 pixel. A vegetation-index pixel may mix plot, path, and neighboring land. The UI should not paint a pixel-derived estimate as a precise plot observation. Show spatial resolution, date, cloud status, and mixed-pixel caveat; link the value to the aggregation method and uncertainty. PlotPure or another sub-pixel inference remains experimental until validated and must show its warning.

Maps need keyboard-operable controls and a non-map alternative for inspecting coordinates, area, and plot name. On small screens, drawing and form input should remain usable without tiny vertex handles. A touch target should not require high precision or a stylus. Explain that basemap shifts and GPS accuracy can exceed the size of the plot, and request user confirmation of geometry when source precision is inadequate.

## Scenario, uncertainty, and intervention UX

A scenario card should display assumptions alongside outputs: crop and variety configuration, sowing date, irrigation plan, weather source or scenario, soil evidence, model version, and run status. Compare scenarios on the same axes and time basis. Do not let one card use measured soil while another silently substitutes a generic estimate. Identify assumptions that differ and show warnings persistently.

For uncertainty, distinguish input range, parameter uncertainty, weather variability, model discrepancy, and measurement uncertainty when available. A single confidence badge can conceal these separate sources. Present intervals with their coverage level and evidence status; “90% interval” is not “90% chance the farm will get this yield” unless the calibration design supports that interpretation. Where an unvalidated salinity, nutrient, agrivoltaic, or unvalidated crop configuration contributes, its must-show warning cannot be dismissed by an agent or client preference.

Recommendation flow separates draft, review, approval, and execution. The user sees expected outcomes, downside, constraints, source evidence, and what changes if they approve. A human-only approval action should require a fresh token bound to the proposal and expire safely. After execution, record what actually happened; the interface must not mark a recommendation as completed merely because a user clicked approve. The later outcome workflow records observations separately from model predictions.

## Offline behavior, accessibility, and localization

Offline support should queue only operations designed to be replayed safely. A queued plot edit or observation needs a stable idempotency key and visible timestamp; a destructive action or approval may require online authorization. When replay fails, preserve the user’s draft and explain whether the issue is validation, permission, stale version, or network. A conflict should offer a comparison and explicit resolution, not silently overwrite server state. The UI must show offline status and last successful sync time.

Accessibility includes semantic headings, labels, keyboard navigation, visible focus, text alternatives for charts and map summaries, contrast, reduced motion, and screen-reader announcements for async job status. Test critical flows with automated accessibility checks and manual keyboard use. Localization covers controls, errors, help, dates, units, and consent text; Hindi should not be limited to a translated landing page. Do not translate crop scientific names or legal meanings carelessly; provide a reviewed glossary and preserve original terms where needed.

Responsive design should support narrow mobile screens and desktop comparison workflows. Avoid presenting dense tables as the only way to compare scenarios on a phone. Use collapsible detail while keeping warnings and decision-critical fields visible. A compact layout may reorder presentation, but it must not hide uncertainty or turn a warning into an optional tooltip.

## Alternatives and trade-offs

Use browser storage sparingly and classify queued data by sensitivity and reversibility. A local editable draft may be appropriate; storing raw laboratory PDFs or authentication secrets may not be. If offline requirements are strong, design an encrypted device store, expiry policy, logout cleanup, and clear deletion behavior before promising that the application “works offline.”


| Design choice | Benefit | Trade-off |
|---|---|---|
| Server-computed science | One tested implementation | Network latency and service availability |
| Client-side form checks | Immediate feedback | Must not replace server validation |
| Offline queue | Works during connectivity gaps | Conflict and replay complexity |
| Raster map styling | Fast spatial overview | Can imply false pixel-level precision |
| Progressive detail | Mobile-friendly | Critical warnings must stay visible |

A map is only one way to represent property structure. A list or plot card view is essential for users who cannot operate a map, whose geometry is uncertain, or whose assistive technology cannot use the drawing widget. Multiple views should share the same server-backed plot identity and state.

## Limitations and unresolved questions

Usability testing must include mistakes, not only successful tasks. Ask participants to find a missing-data warning, correct an OCR value, cancel an action, and explain what the displayed interval means. Their interpretation is evidence about interface comprehension, not evidence that the underlying crop or soil model is valid. Record the boundary between these forms of evidence.


The React interface cannot make an uncertain source measurement more accurate. Better colors, charts, and animations may increase perceived authority, so visual polish must be matched with visible evidence labels. Map imagery can have registration error; remote sensing may be mixed-pixel; and language translation may change technical nuance. These limitations belong near the relevant interaction, not only in an appendix.

External identity, SMS, push notifications, basemap tiles, and offline storage configuration depend on deployment choices. A browser cache must not become an undocumented store for sensitive reports or tokens. The server remains authoritative for authorization, retention, and model status. Test in the supported browsers and devices, and treat an untested mobile flow as incomplete rather than assuming CSS responsiveness is enough.

## Build-yourself exercise

Use a test fixture with a deliberately mixed pixel around a small plot and ensure the label states its spatial limitation. Test a screen-reader sequence and keyboard-only map edit. If a chart cannot be described in text without losing the key conclusion, redesign its annotation. Capture browser and viewport versions so layout defects can be reproduced.


Trace the document parser workflow from upload request through review and confirmation. Identify where OCR confidence and provenance appear, what happens when the user corrects a value, and how the original file remains linked. Then inspect the map drawing flow: verify that the mapping library returns geographic coordinates and that the server projects with pyproj rather than deriving coordinates from screen location. Add a Playwright test that draws a polygon and checks the returned geometry and area label.

For one prediction card, list every required display field: value, unit, source, timestamp, model version, uncertainty interval, and must-show warning. Create a screen-reader-friendly textual alternative to the chart. Simulate a failed job response and an offline queue conflict, then verify the user’s work remains recoverable. Do not use mocked API responses to claim full-stack integration unless the test explicitly identifies the mock boundary.

## Common mistakes

Also ensure that translated numbers and dates retain locale-aware parsing without changing the underlying units. A decimal comma, local calendar display, or translated unit label must map to the same validated canonical quantity. Keep the stored value and unit explicit, and avoid parsing localized display text as scientific input.


- Reimplementing a scientific equation in a React component.
- Treating a browser form default as measured farm data.
- Converting map pixels to coordinates without a geographic projection.
- Hiding a must-show model warning behind a dismissible tooltip.
- Presenting mixed Sentinel pixels as precise plot observations.
- Assuming OCR output is confirmed because it has a confidence score.
- Replaying a destructive offline action without authorization.
- Showing an empty chart for provider failure or access denial.
- Translating only the navigation while leaving consent and errors untranslated.
- Building a map-only workflow without keyboard and list alternatives.

A subtle presentation error is plotting scenarios with different units or weather periods on a shared axis without labeling the mismatch. The client should refuse an invalid comparison or make the transformation explicit. Visual alignment can communicate a false scientific equivalence even when every individual number is technically correct.

## Key takeaways

Measure interaction quality through task completion, error rates, time, and comprehension. A low-friction interface that encourages users to confirm incorrect extractions is not a success. Review the workflow for whether evidence is accurately understood and whether users can recover from corrections, conflicts, and service errors without losing their work.


- The React client is a workflow and presentation layer; Python services own scientific calculations and authorization.
- Display provenance, units, uncertainty, model version, and warnings with every decision-relevant output.
- OCR-derived fields require human confirmation before becoming canonical evidence.
- Plot geometry uses geographic coordinates and explicit CRS transformation, never screen-pixel inference.
- Sentinel-2 observations are sub-pixel context for the pilot plots, not direct precise plot measurements.
- Offline replay must be idempotent and conflict-aware; destructive operations need online safeguards.
- Accessibility, mobile behavior, and complete localization are part of correctness.

The interface should make it easy to ask “where did this value come from?” and “what would change this recommendation?” If those questions cannot be answered from the visible workflow, the design is not yet transparent enough for scientific decision support.

## Study questions

1. Which computations must remain on the Python side of the API boundary?
2. How should an OCR value be presented before a reviewer confirms it?
3. Why is a map basemap not a surveyed plot boundary?
4. What makes Sentinel-2 interpretation difficult for the three pilot plots?
5. What metadata should accompany a yield interval?
6. Which offline operations are unsafe to replay automatically?
7. What is the purpose of generated OpenAPI types, and what do they not guarantee?
8. How can the UI show uncertainty without overstating calibration?
9. Which controls should be included in a mobile map alternative?
10. Why should scenario comparison reject incompatible units or periods?

Answers appear in Appendix E1. Chapter 14 examines agent workflows and the boundary between language assistance and executable tools.

## Source notes

The source paths cited here identify interfaces present in this checkout, not guarantees about an active deployment. Client integrations, translations, and remote map tiles can change between builds. Tie screenshots and usability results to a code commit and application version so later reviews can determine which behavior was evaluated.


The client API adapter is `frontend/src/api/client.ts`; domain types and generated contract types live under `frontend/src/api/`. The backend contract is Python/FastAPI. Pilot plot areas and the sub-pixel design fact are defined in `docs/spec_digest.md`. The codebase contains interactive plot planning, onboarding, offline queue, and i18n surfaces, but deployment-specific basemap availability and identity services must be checked in the target environment.

The chapter follows architecture decision D5. It does not claim that every browser, screen reader, or Hindi translation has been experimentally validated. Check the latest test index and Playwright output for measured coverage. A layout that compiles or renders is not by itself evidence of accessibility or field usability.

## Further reading

Map providers impose their own attribution and offline-use requirements; confirm them before embedding tiles. Review privacy and consent language with the applicable governance process. For accessibility, automated scanners detect only a subset of barriers, so combine them with keyboard, screen-reader, zoom, and user testing. Save issues and retest the actual supported browser matrix.


Review the React client’s component and API boundaries, OpenAPI generator, and current Playwright tests. Read WCAG 2.2 guidance and map-library CRS documentation for the deployed versions. For remote sensing, consult the data provider’s spatial resolution, geolocation uncertainty, cloud mask, and product-level metadata. Resolution alone does not describe the effective footprint or establish plot-level accuracy.

Before a pilot, conduct task-based testing with representative users: create a property, draw or correct a plot, review a report, compare scenarios, inspect a warning, and export or delete data. Record completion errors and misunderstandings, not only satisfaction ratings. Add translated consent and support content reviewed by a fluent domain speaker. Chapter 14’s agents may support these workflows but cannot replace explicit user authorization.

