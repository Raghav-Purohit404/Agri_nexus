# W4-B measured operation and contract counts

| Measurement | Count |
|---|---:|
| V2-10 documented service operation groups | 20 |
| OpenAPI HTTP operations | 49 |
| OpenAPI paths | 40 |
| OpenAPI operations with a JSON 200 response schema | 46 |
| New V2-10 HTTP operations added in this batch | 11 |
| Remaining `501` responses in `farm_twin/api` | 0 |
| PostGIS API + ORM schema integration checks passed | 8 |
| New frontend runtime contract tests passed | 3 |
| Categorized upload types | 12 |
| Categorized document endpoints added | 2 |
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


## Post-demo categorized document persistence extension (2026-12-01)

Alembic revision `0004_document_ingestion` was applied additively to the live PostGIS database. The new `document_upload` table stores uploaded bytes and metadata, enforces the category and size/date constraints, and associates each document with a farm and optional plot. `DocumentUploadRepo` detects same-owner, same-farm, same-plot, same-category content duplicates. Batch writes validate every association before one transaction commits; the API audit records retain identifiers and hashes only.

The upload endpoint supports 12 categories and validated PDF, UTF-8 CSV/text, JSON/GeoJSON, and ZIP payloads up to 25 MiB per batch. Documents are explicitly `IMPORTED`, `PENDING_PARSER`, and `PENDING_REVIEW`; category-specific parsers and correction workflows are not configured. OpenAPI currently measures 49 operations / 40 paths / 46 operations with JSON 200 response schemas.

Verification: `tests/test_api.py` plus `test_orm_schema_divergence` — 8 passed on real PostGIS; focused Ruff passed; `tools/generate_openapi_types.py` emitted 49 operation contracts. Full destructive Alembic downgrade/upgrade cycle was NOT RUN; revision 0004 was applied forward and ORM/schema divergence passed.
