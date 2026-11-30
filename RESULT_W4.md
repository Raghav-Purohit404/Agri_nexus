# W4-B measured operation and contract counts

| Measurement | Count |
|---|---:|
| V2-10 documented service operation groups | 20 |
| OpenAPI HTTP operations | 46 |
| OpenAPI paths | 37 |
| OpenAPI operations with a JSON 200 response schema | 44 |
| New V2-10 HTTP operations added in this batch | 11 |
| Remaining `501` responses in `farm_twin/api` | 0 |
| PostGIS API integration tests passed | 4 |
| New frontend runtime contract tests passed | 3 |
| Full Python test suite | 160 passed, 17 skipped, 3 xfailed |
| Frontend production build | 1 passed |
| Ruff checks on changed API/test/generator files | 1 passed |
| Evaluate adapter route success cases | 1 |
| Missing scientific adapter 503 cases | 1 |

V2-10 groups counted from the prompt: properties; plots; zones/layouts; observations; uploads/confirmation; quality; scenarios; simulation; optimisation; evaluation; spacing; hydraulics; shading; emulator what-if; recommendations/approval; outcomes; calibration; models; weather; farmer profile/preferences.

Commands measured:

- `.venv311\Scripts\python.exe -m pytest tests\test_api.py -q` — 4 passed.
- `npm test -- --run tests/unit/api/runtime.test.ts` — 3 passed.
- `npm run build` from `frontend/` — passed.
- `.venv311\Scripts\python.exe -m pytest -q` — 160 passed, 17 skipped, 3 xfailed.
- `.venv311\Scripts\ruff.exe check farm_twin\api\routers.py farm_twin\api\service.py tests\test_api.py tools\generate_openapi_types.py` — passed.
