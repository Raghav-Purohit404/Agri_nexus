# W2-C live provider verification

**Date:** 2026-11-30  
**Status:** PARTIAL. Live weather adapters and fixture contracts verified; unavailable credentials/files and SoilGrids latency remain open.

| Provider | Result | Evidence |
|---|---|---|
| Open-Meteo archive | PASS: HTTP 200, two dates, adapter parsed values and gridded provenance. | `tests/fixtures/providers/live_2026-11-30/open_meteo.json`; fixture SHA-256 `b2c14139627ad0100ce7a57eacbdb727273721ec18dce746cd11512d62ada45b` |
| NASA POWER daily point | PASS: HTTP 200, two dates, adapter parsed values and wind conversion. | `tests/fixtures/providers/live_2026-11-30/nasa_power.json`; fixture SHA-256 `e20104c1f84636bf9df1c68b35f9c18086595332441a048a354b45baac0ffad3` |
| SoilGrids v2 direct query | HTTP 200, returned null clay mean; parser keeps it absent. | `tests/fixtures/providers/live_2026-11-30/soilgrids.json`; fixture SHA-256 `82ac2bc5e62ba20a7d8f0614f08feb5f53f4a5cc132f07c76e6a2bc32a7fdd28` |
| SoilGrids provider full profile | NOT RUN to completion: timed out at 20 s. | Provider adapter command documented in `docs/provider_verification.md`. |
| Agmarknet | NOT RUN: API key and verified resource ID absent. | Provider requires both, no credentials were present. |
| IMD | NOT RUN: no registered source files available. | File-based loader remains available for supplied downloads. |

The live fixture tests are `tests/test_live_provider_fixtures.py` (3 passed). Data are IMPORTED grid responses, not plot measurements. They do not validate any crop model.

W2-B DSSAT container check: Docker Engine 29.9.3 is installed; no DSSAT image was present and the checkout has no DSSAT Dockerfile. Build/pull/run: NOT RUN because no build definition or known image was supplied.
