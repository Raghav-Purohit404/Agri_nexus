# Live provider verification

**Run date:** 2026-11-30 (Asia/Kolkata)  
**Workspace commit at capture:** `dea5242`  
**Fixtures:** [`tests/fixtures/providers/live_2026-11-30`](../tests/fixtures/providers/live_2026-11-30/manifest.json)

| Provider | Live result | Evidence |
|---|---|---|
| Open-Meteo archive | HTTP 200 for Jodhpur, 2025-01-01 through 2025-01-02; adapter parsed two daily rows. | Raw response and SHA-256 in fixture manifest; three live-fixture tests pass. |
| NASA POWER daily point | HTTP 200 for the same coordinates/dates and `WS10M`; adapter parsed two daily rows including radiation and wind conversion. | Raw response and SHA-256 in fixture manifest; three live-fixture tests pass. |
| SoilGrids v2 | Direct query HTTP 200, but requested clay mean was null. Full provider profile request timed out after 20 seconds. | Raw direct response and SHA-256 saved; parser test confirms null is not promoted to an estimate. |
| Agmarknet | NOT RUN. `data.gov.in` API key and verified resource ID are absent. | Provider refuses to run without both. |
| IMD | NOT RUN. The file loader needs registered IMD gridded files; none are present. | No stable anonymous REST endpoint configured. |

These are imported gridded inputs, not plot measurements. No crop or field validation is inferred from them. Responses are small two-day checks; they do not establish long-term provider availability or full schema coverage.
