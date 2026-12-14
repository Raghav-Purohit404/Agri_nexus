# 12 — Backend architecture: contracts around the scientific core

## What you will learn

These boundaries also make failure understandable. If a weather provider times out, the request should identify that source and expose a retryable state where safe. If a numerical service rejects an impossible input, the API should preserve the reason without leaking internal stack details. An opaque 500 response frustrates users; a misleading 200 response undermines trust.


This chapter explains how the Python scientific engine is exposed through a stable application boundary. You will trace a request from an authenticated client through schema validation, authorization, an application service, a transaction or durable job, and a provenance-bearing response. We distinguish HTTP mechanics from domain rules, long-running simulation from synchronous CRUD, and the API contract from internal database classes. You will learn how idempotency prevents duplicate writes, why uploads require size and content checks, how a shared rate limiter differs from an in-process counter, and what a health endpoint can and cannot prove. The code listing comes from the repository’s FastAPI adapter. HALO remains behind a boundary and is not implemented here. By the end, you should be able to review an endpoint for reproducibility, privacy, observability, and scientific provenance.

## Prerequisites

Treat generated OpenAPI as a compatibility artifact. A client built against an older schema may remain in use while the server evolves, so removal or semantic change should be deliberate. Additive optional fields are usually safer than changing the meaning of an existing field. For a scientific quantity, changing units without changing the field name is a breaking change even if the JSON remains valid.


Chapters 1 and 2 describe the system boundaries and Chapter 5 covers provenance. The application is a Python service with a separately deployed React client; D5 records this product decision. The user interface calls the FastAPI API over versioned JSON contracts and does not compute scientific results. Within Python, Pydantic request and response types validate boundary values, application services coordinate repositories and tested domain services, and ORM objects remain persistence details.

A request may produce an immediate result or a job identifier. Simulation, optimization, and calibration work can outlast an HTTP connection and should be represented as durable jobs with observable status. A job record is not scientific output by itself: its result must include input versions, model versions, seeds, and provenance needed to reproduce the computation.

## Chapter in brief

A reliable service also makes operational status discoverable. A job response should say queued, running, succeeded, failed, or cancelled with timestamps and a result pointer. A failed external dependency should say which capability is unavailable. Users should not have to interpret a blank panel as “no data,” because blank may instead mean authorization denial, a provider outage, or a failed run.


A well-designed backend makes application behavior explicit while keeping scientific kernels pure. Authentication identifies a principal; authorization checks the requested operation against the resource; schema validation checks shape and units; application services coordinate transactions and jobs; domain services perform tested calculations; persistence adapters record results and audit events. Idempotency keys protect retried writes, shared rate limiting applies consistently across workers, and append-only audit records make sensitive actions reviewable. Health and readiness endpoints distinguish process liveness from required dependency availability. API success is not scientific validation, and an HTTP response should never erase provenance, uncertainty, or model warnings.

## Request path and responsibilities

A typical state request starts with a bearer token, request ID, path parameters, and query string. The API validates the identifier and date, authenticates the caller, authorizes access to that property, and invokes the application service. The service reads the appropriate data through repositories, calls the state engine or read model, and assembles a response schema. The response contains units, value source, uncertainty where available, and model version. At no point should the route itself calculate evapotranspiration or crop growth.

Each boundary should have one responsibility. The transport layer translates HTTP concerns into typed service inputs and maps expected domain errors to stable status codes. The application layer enforces use-case ordering and transaction boundaries. Domain models enforce invariants independent of HTTP. Repositories map records to persistence. Scientific functions accept explicit inputs and return deterministic results. This separation lets tests target a scientific equation without a running web server and lets another client use the same application contract.

The current API module includes a factory that accepts an injected service. An unconfigured application returns an explicit service-unavailable response rather than pretending to have stored data. This is an important failure mode: a demo configuration or missing PostGIS connection must not produce a plausible fabricated property state.

```python path=farm_twin/api/routers.py lines=55-70
# request dispatch and synchronous/async service boundary
```

The adapter merges path and payload context for authorization, forwards query and idempotency metadata, and handles either an async service or a synchronous service executed in a worker thread. Keeping this boundary visible makes it easier to audit whether authorization occurs before dispatch and whether request metadata reaches the application service.

## Typed contracts and versioning

Requests should describe intent, not database layout. A `CreatePlot` contract can carry geometry, declared CRS, area units, and a name; it should not expose an ORM primary key or database column naming scheme. Responses should include stable identifiers and explicit units. Version the API under `/api/v1`, publish its OpenAPI schema, and make incompatible changes through a planned version transition rather than silently redefining a field.

Validation should reject malformed geometry, invalid unit values, dates outside supported ranges, negative quantities where physically impossible, and provenance categories not in the enumerated set. Missing data must remain missing rather than being converted to zero by a default. An estimated value should carry its method and uncertainty. A model-predicted response should be clearly separate from a measured observation. Unit validation at the API edge protects internal calculations from accidental hectare/square-metre or litre/cubic-metre mix-ups.

A schema is not a substitute for authorization. A user can submit a valid identifier for a property they do not own. Check permissions on every resource operation, including nested plots, documents, scenario runs, observations, exports, and deletion. For write actions, authorize the specific transition, not merely access to the resource. Approval tokens should bind to an action, arguments, actor, and expiry, and must not be replayed.

## Durable jobs and idempotency

Long calculations should be submitted as jobs. The API persists a job request and returns a stable job identifier; a worker claims the job, records progress, executes the service, and stores a terminal status and result reference. Retry policy must distinguish safe retry from duplicate side effects. A deterministic simulation can be retried with the same input manifest and seed; a payment or email cannot be blindly repeated. The job record should retain failure category and a correlation ID without leaking secrets or personal document text.

Idempotency keys handle client retries after a timeout. A write request with a previously seen key and identical normalized request should return the original result. Reusing the key with different arguments should fail. The key and request hash need a uniqueness constraint in durable storage, not a per-process dictionary, so multiple API workers agree. Keep the idempotency record for a declared retention period and avoid storing unnecessary raw payloads.

A job queue is not automatically durable simply because it is asynchronous. If queue state exists only in memory, a restart can lose work. Persist the job before acknowledging it, make worker claims lease-based or otherwise recoverable, and define what happens to a job interrupted during simulation. The job result should be immutable and tied to a content-addressed input manifest whenever practical.

## Security, privacy, and operations

Authentication and role-based authorization protect tenant boundaries. Apply property scoping in queries, not only in UI filters. A privacy export should include the subject’s permitted records and provenance; deletion should follow documented retention and legal constraints while preserving non-personal append-only audit evidence where allowed. Document uploads need a size limit, content-type sniffing, malware scanning boundary, private object storage, access checks, and a review state. OCR-derived fields are estimates requiring human confirmation, not measured facts.

Rate limiting must be shared across API workers. A local counter resets on restart and gives each worker a separate allowance. Use a transactional database-backed bucket or Redis with an atomic script; define the identity key, route class, window, burst behavior, and response headers. Audit logs should be durable and append-only for sensitive actions such as exports, deletion, approvals, authentication failures, and configuration changes. Avoid writing access tokens, secrets, or full sensitive documents to logs.

Liveness answers whether the process can respond. Readiness checks whether required services, such as PostgreSQL/PostGIS and a job queue, are usable. A degraded optional provider should be reported as unavailable without making core readiness lie. Expose dependency status carefully; public health responses should not disclose hostnames, credentials, or internal stack traces. Structured logs use request/job IDs so an operator can follow one request across API and worker.

## Alternatives and trade-offs

The modular monolith remains a strong option for early deployments because a single release can keep API contracts and scientific services aligned. It still needs independent modules, clear dependencies, and tests around seams. If a worker is separated later, define serialized job inputs and outputs carefully; Python object pickling is not a durable cross-version contract.


| Pattern | Benefit | Cost or risk |
|---|---|---|
| Synchronous endpoint | Simple request/response | Client timeout for long simulation |
| Durable job API | Recoverable work and progress | Worker and queue operations |
| In-process rate counter | Minimal setup | Not shared, reset on restart |
| DB/Redis limiter | Multi-worker consistency | Contention or service dependency |
| ORM objects as API schema | Fast prototype | Database changes leak to clients |

A monolith can still have clear modular boundaries and is often a reasonable first deployment. Splitting services prematurely increases network, deployment, and consistency risks. Keep the scientific core importable without FastAPI or a database, then add distribution only when load, ownership, or isolation needs justify it.

## Limitations and unresolved questions

A running local development server does not prove production availability, disaster recovery, or security. Those require deployment tests, secrets management, backup restoration, monitoring, and operational ownership. The textbook can specify those behaviors and show verification commands, but claims about an external cloud account or identity configuration require evidence from that actual deployment.


The repository has Python API routes and application-service interfaces, but external identity-provider configuration, production object storage, malware-scanning deployment, and provider credentials are environment concerns. Their existence must not be inferred from route definitions. Where an adapter is not configured, return a transparent unavailable state and document the required configuration. Test against the real PostgreSQL/PostGIS service for persistence and spatial behavior; do not replace it with a mocked database when claiming integration verification.

API contracts can evolve, but historical results need stable interpretation. Store the response schema version, model version, input manifest, and code commit with a simulation record. A user reading a past recommendation should see the original assumptions even if the current service has newer models. Retention and privacy export must balance reproducibility with data minimization and applicable governance.

## Build-yourself exercise

For one read endpoint, write a minimal OpenAPI contract test that checks its path, method, required fields, units, and response shape. For a destructive action, test denied access, valid approval, expired approval, and repeated approval-token use. Store audit events with a stable request identifier and verify their persistence after a service restart.


Trace one endpoint from route declaration through `dispatch`, authorization, service method, repository, and response model. Identify where a missing dependency is converted into a safe error. Then write a contract test for an unauthorized user and a service-unavailable test. For a long simulation, specify the durable job lifecycle and restart behavior before adding a worker. Do not test only the happy path; retries, duplicate keys, malformed geometry, expired approval, and worker interruption define much of the safety contract.

For each route, ask whether it reads an observation, creates a simulation, or changes farm configuration. Keep those actions distinct in names, schemas, and audit events. Include request and response examples with explicit units, provenance, and uncertainty. A minimal contract is often safer than one that guesses optional fields or silently applies defaults to absent scientific inputs.

## Common mistakes

Another common mistake is returning internal exception text or database details to the caller. Map known validation and conflict cases to stable safe messages, correlate unexpected failures with server-side logs, and avoid placing personal data in tracebacks or job metadata. Error design should help recovery without exposing implementation details that could compromise the service.


- Putting scientific calculations in route handlers or frontend code.
- Treating authentication as equivalent to resource authorization.
- Keeping rate limits or idempotency state only in one worker’s memory.
- Returning success before a durable job has been recorded.
- Treating a queued job as an immutable scientific result.
- Hiding provider-unavailable states behind fabricated defaults.
- Logging secrets, uploaded document contents, or unnecessary identifiers.
- Exposing ORM records as permanent API contracts.
- Assuming health means the database and workers are ready.
- Calling a route operational when its required adapter is not configured.

A subtle error is allowing one user-controlled property ID to determine a tenant query without applying the authenticated tenant scope. Authorization must be enforced close to data access as well as at the route boundary. Defense in depth is especially important for exports, deletion, and documents because their consequences are not limited to displaying a wrong value.

## Key takeaways

A consistent error envelope can carry a machine-readable code, a human-readable message, request ID, and retry guidance. It should not include raw SQL, secret values, or a document excerpt. Stable error behavior is part of the API just like a successful response, so clients can handle provider outages and conflicts without guessing.


- The API transports validated intent; tested services own domain decisions and scientific calculations.
- Every response should preserve the distinction among measured, imported, estimated, predicted, and missing values.
- Jobs, retries, idempotency, rate limits, and audit records need durable shared state.
- Authentication, authorization, privacy, and upload review are part of the contract.
- Liveness and readiness answer different operational questions.
- A route definition does not prove that an external provider, queue, or security adapter is configured.
- Past results require stable model, data, and schema metadata.

Review backend changes through both contract tests and scientific-service tests. A backend can return valid JSON while violating units or provenance; it can also compute correct results but expose another tenant’s records. Both classes of failure matter to a trustworthy digital twin.

## Study questions

1. Which responsibilities belong in the route, application service, domain model, and scientific kernel?
2. Why must the API distinguish missing from zero?
3. What does an idempotency key protect, and how should conflicting reuse behave?
4. Why does an in-memory rate counter fail with multiple workers?
5. Which evidence belongs with a durable simulation result?
6. What does readiness prove that liveness does not?
7. Why must a valid property identifier still be checked against the caller’s permissions?
8. How should an OCR-derived value be represented before confirmation?
9. What should happen when an optional provider is unavailable?
10. Why are API version and model version both needed?

Answers appear in Appendix E1. Chapter 13 moves to the React client while keeping scientific and authorization logic on the Python service.

## Source notes

The code listing is generated from the checked-in Python source at build time, with source path, line range, and hash. If the source line selection changes, rebuild the volume so the rendered code reflects the current contract. Code excerpts are not evidence that a production adapter is configured; consult tests and environment-specific configuration for operational status.


The API adapter is in `farm_twin/api/routers.py`; application orchestration is in `farm_twin/api/service.py`; job boundaries and runtime configuration are adjacent modules. The source contains route-level behavior and injected service seams. Production OIDC, deployment-specific rate store, object storage, and virus scanner configuration should be verified in the target environment before claiming they are operational.

The architecture follows D5: React is the client, while Python remains responsible for application and scientific behavior. OpenAPI is the API contract source. A generated frontend type is a client convenience and must be refreshed from that contract rather than manually diverging. Check actual code and tests for current capabilities; the chapter describes patterns and names known boundaries, not unverified deployment state.

## Further reading

Review database migration procedures together with the API rollout plan. A schema migration may temporarily coexist with old and new application instances during deployment. Expand-migrate-contract patterns can reduce downtime, but they require careful compatibility tests. Run the API against the migrated real database in a disposable integration environment before promoting schema changes.


Read the FastAPI and Pydantic documentation for the versions pinned in the project, SQLAlchemy transaction guidance, and the repository’s API README. Examine tests for idempotency, RBAC, job recovery, and PostGIS persistence. Review OWASP guidance on API authorization and file upload handling when implementing deployment controls. The purpose is not to import a checklist blindly, but to connect each control to a concrete threat and test in this service.

Before deployment, review the OpenAPI diff, authorization matrix, migration state, rate-limit store, audit retention policy, and readiness dependency list. Capture a reproducible runbook with startup, backup, restore, and failure procedures. The next chapter discusses the client boundary and why a polished interface must remain a viewer and workflow surface rather than a second scientific engine.
