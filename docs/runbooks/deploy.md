# Deployment runbook

## Before deployment

1. Review [RELEASE_NOTES.md](../RELEASE_NOTES.md) and [SECURITY_CHECKLIST.md](../SECURITY_CHECKLIST.md).
2. Use an immutable image digest and reviewed configuration. Supply secrets via the deployment secret manager; do not use the local PostGIS password for a network-exposed deployment.
3. Confirm the database backup is current and restore-tested. Check the migration plan and storage capacity.
4. Set `FARM_TWIN_CORS_ORIGINS` to the exact UI origins. Configure authentication, shared rate limiting, TLS termination, logging, and monitoring in the hosting environment.

## Deploy

1. Build and scan the image in CI; review the generated CycloneDX SBOM and license audit.
2. Apply migrations from the release image using the deployment job (local Compose: `docker compose run --rm api alembic upgrade head`).
3. Start services with the deployment platform or `docker compose up -d` for local development.
4. Wait for PostGIS readiness and check API health: `curl http://localhost:8000/api/v1/health`.
5. Check `http://localhost:8000/api/v1/openapi.json`, worker readiness, and UI availability. Review startup logs for migration, provider, or secret errors.
6. Run `python -m tools.load_test_api --url http://localhost:8000`; inspect `docs/load_test_result.json`.
7. Observe errors, latency, database health, and model identity during rollout. Halt promotion and follow the rollback runbook if gates fail.

The API defaults do not supply a production identity provider or durable rate limiter. Confirm those controls before public exposure.


## Measured local API latency sample

On 2026-12-13, `tools/load_test_api.py` sent 100 requests (50 each to `/api/v1/health`
and `/api/v1/openapi.json`) at concurrency 10 against the local API. All 100 requests
succeeded; measured p50 was 221.83 ms, p95 354.33 ms, p99 371.90 ms, total request
batch duration 2.33 s. Raw measurements and UTC start/finish are in
`docs/load_test_result.json`. This endpoint mix excludes authenticated writes, database
contention, scientific simulations and production topology; do not treat it as a
production capacity result.
