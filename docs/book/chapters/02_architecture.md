# 02 — Architecture: one property, explicit boundaries

## What you will learn

You will trace a user action from the React planner to a Python API, through a service boundary and into persistent state or a scientific kernel. You will learn why the repository has separate domain, data, model, state, API, and presentation packages; how a property and plot become stable identities; where an asynchronous job belongs; and what the current runnable demo does not prove. By the end, you should be able to follow a request without confusing a UI component with a scientific model, identify a boundary where provenance or authorization must be checked, and explain how the architecture can add a new crop or region without rewriting the entire engine. You will also practice reading a real Pydantic entity and locating the test and persistence code that surround it.

You will also be able to distinguish a synchronous read from a durable command, and to explain why an API contract should name failure states as deliberately as success states. Treat this as a map-reading chapter: the skill is not to memorize every folder, but to find the owner of a decision and the evidence for its behavior. When the repository has moved on, repeat the trace against the current source and update your notes.

## Prerequisites

Read Chapter 1 and be comfortable opening a Python package, importing a class, and following an HTTP request. You do not need to know SQLAlchemy or React internals; this chapter introduces them only as architectural roles. A minimal understanding of JSON and database rows will help. Keep three questions in view while reading: who owns this data, which layer may change it, and what evidence survives the boundary? Later chapters describe the scientific equations and uncertainty machinery in detail. This chapter focuses on the seams between them. Repository paths and names can evolve, so use the project map and the current source files rather than relying on a remembered directory tree. The printed snippet is frozen to a source hash for this build; if your checkout differs, compare the hash and line range before treating it as the current implementation.

You should be willing to read a test assertion alongside an implementation, because this is how we avoid mistaking a design comment for a guarantee. You may skip the database terminology on a first pass, but return to it before claiming that a feature is integrated. The later system chapters will return to the same boundaries with crop water, energy, and finance examples.

## Labs in this chapter

There is no numerical programming lab assigned here. Build a request trace instead. Choose the property plot list shown in the planner, follow its frontend API client to the matching FastAPI route, locate the repository method that persists the change, and identify the test that exercises the path. Record each boundary and the type or JSON shape that crosses it. Then choose one value on the path, such as area or geometry, and mark whether it is measured, imported, estimated, model predicted, or missing. A useful trace ends with a concrete answer about what the UI receives when the service is not configured, the database is unavailable, or authorization fails. Compare your trace with the route construction in `farm_twin/api/routers.py`, SQL persistence tests in `tests/test_persistence_repositories.py`, and the React client under `frontend/src/`. This exercise is a small architecture lab: it trains you to verify behavior from code and tests rather than infer it from a screen.

## Chapter in brief

The architecture divides responsibility by the kind of change each component owns. Domain models express property concepts and invariants. Ingestion adapters convert external files and providers into reviewed, provenance-bearing records. Scientific modules implement equations behind explicit inputs and outputs. The state engine coordinates model interactions. Persistence stores versioned records and run outputs. FastAPI exposes validated contracts and authorization checks. React presents workflow and status without calculating agricultural science. Workers execute longer simulation and optimization jobs. Tests cross these boundaries selectively, with PostGIS-backed tests for spatial persistence and pure unit tests for deterministic scientific kernels. The design is layered, but not a collection of isolated calculators: state and service contracts connect models so a decision can propagate to future conditions. The demo stack is runnable and some routes are integrated; provider credentials, actual farm observations, and field validation remain separate prerequisites.

This chapter treats architecture as a way to constrain change: user-interface changes should not alter the crop equations; provider outages should not erase uploaded evidence; and a worker restart should not silently discard a submitted run. A clear seam lets the team test each claim with the right method and keep the project reproducible as it grows.

## Start with the dependency direction

A maintainable system lets volatile details change near the edges. The user interface changes often as farmers and researchers learn what is useful. Weather-provider APIs and document formats also change. Agricultural equations should change more deliberately and be testable without a browser, database, or network. This suggests a dependency direction: interface and adapters call application services; services invoke domain contracts and scientific kernels; kernels depend on typed inputs and numerical libraries, not on React components or HTTP request objects. Persistence adapters implement repository contracts used by services. When the database changes, the crop equation should not need to know.

The repository reflects this intent in packages such as `farm_twin/domain`, `farm_twin/data`, `farm_twin/models`, `farm_twin/state`, `farm_twin/db`, `farm_twin/api`, and `frontend`. The path map (`docs/spec_to_repo_map.md`) associates requirements with modules and waves. A path map is useful navigation, not proof that every mapped feature is mature. For each module, status distinguishes coded, tested, integrated, and validated. An architectural diagram should therefore show both the intended flow and the current evidence boundary; otherwise, readers may mistake a planned interface for a functioning provider or a tested kernel for a validated model.

A pure kernel is a function of explicit inputs. For example, a reference evapotranspiration calculation should receive weather values and site context, check missingness and units, and return a value with a clear time basis. It should not load an API key or query a database. The service layer can obtain weather, construct the validated input, call the kernel, and persist the result with its model version. This separation makes a hand-calculated equation test possible and makes an API retry harmless if the job is idempotent.

## Domain identity and geometry

The property is the ownership boundary for local settings such as time zone, currency, and land-unit display factors. A plot has a stable identity and references its owning property. Arbitrary polygon shape is allowed; plot area is stored in square metres after projection into a local metric coordinate reference system. Geographic longitude and latitude are not planar metres. Consequently, area cannot be correctly computed by multiplying degree differences. The geometry service transforms WGS84 input using an explicitly selected projection and preserves the source geometry for traceability.

The current domain source uses Pydantic models and Shapely objects. A small excerpt shows the actual property/plot contract rather than a paraphrase:

```python path=farm_twin/domain/property_plot.py lines=43-63
class Property(BaseModel):
    ...
```

The printed listing shows the exact selected source lines and prints the source SHA-256; it stops part-way through the plot fields, so consult the source file for the full entity. The property keeps plot identifiers, while each plot owns `property_id`; the relationship can be checked for consistency at the service or repository boundary. The plot's minimum-area validator protects a basic physical invariant, but it does not establish that the entered boundary is surveyed or that the area is correct. Geometry validity, overlap, and projected area are separate checks described by the GIS module and its tests. Do not infer plot evidence from a Pydantic field's presence: an `area_m2` value can still originate from a user entry, an imported shape, or a derived calculation, and the provenance record determines which claim is justified.

This modeling choice also prevents a common scalability mistake: encoding the pilot's three sizes as fixed application constants. The Jodhpur figures are useful fixtures and demo examples, while the data model accepts other plot sizes and shapes. A region-specific coordinate reference system is configuration derived from location. The scientific engine should receive metres and documented site context, not a universal UTM zone copied from the pilot.

## API contracts and error boundaries

FastAPI routes form a contract for the interface and other clients. Pydantic request models validate structure at the edge; domain validation checks meaning; authorization checks the principal and resource; service methods orchestrate persistence and computation. These are distinct checks. A syntactically valid request may still reference a plot outside the user's property scope, contain an invalid polygon, or ask for an estimate when required measured inputs are absent. Those cases should produce a clear error or an explicitly qualified result, rather than silently inventing a value.

The current API module includes health/readiness, property and plot workflows, document review, weather access, jobs, privacy controls, and scientific operations. The actual route surface has grown beyond the initial blueprint sketch, so verify each endpoint in `farm_twin/api/routers.py` and the integration tests. The authentication middleware also applies rate limits and protects non-public routes; the runtime must be configured with a real service adapter. The frontend should display a service-unavailable state if that contract is missing, not simulate a successful science result.

For short operations, a request can wait for a response. A season simulation or optimizer may take long enough that a client disconnects or retries. The architecture therefore records a job identifier and lets a worker claim a durable queue item, report progress, and store the result. Idempotency keys and input hashes protect against duplicate submissions; a job result should retain model version, data version, random seed, and exact inputs. Cancellation must be cooperative at safe boundaries. A web server process should not hold the only copy of a long computation in memory.

Errors should retain enough context for diagnosis without leaking secrets or personal documents. A scientific mass-balance failure is not the same as malformed JSON, a provider timeout, or a permission denial. Error types and audit records should preserve that distinction. A response can include a stable machine-readable error code and a safe explanation, while detailed traces remain access-controlled in logs.

## Persistence is a boundary, not the scientific model

PostgreSQL and PostGIS provide durable property records and spatial operations. SQLAlchemy maps relational tables into Python objects; repositories translate between storage and domain/service contracts. Alembic revisions make schema changes reviewable. PostGIS geometry columns can enforce SRID and geometry type, while database constraints protect uniqueness and ownership relations. Application validation remains necessary because database constraints cannot express every scientific or workflow rule.

The database must preserve distinctions between observations, estimates, predictions, and actual or simulated financial records. Combining them into a single mutable field makes future calibration and privacy export ambiguous. Append-only observations and audit rows support reconstruction; model runs and predictions are separate artifacts. Deletion requests need explicit retention semantics: removal of a personal upload may differ from an immutable legal audit entry or an already anonymized model aggregate. The implementation must follow the documented retention and consent contract, not the convenience of a cascading delete.

Never mock PostGIS in tests that claim spatial persistence or query behavior. Unit tests can validate pure geometry transformations, but the repository integration tests should connect to a real PostGIS service. A locally passing SQLite test cannot prove that SRID constraints, geometry operators, migrations, or PostGIS index behavior work. Conversely, a database integration test does not validate a scientific model. Test evidence is specific to the layer it exercises.

## The state engine coordinates coupling

The shared state engine is the point where model outputs become inputs to other domains. It applies dated interventions and forcing, executes the configured model order, records fluxes and state deltas, and checks balances. The current engine uses injected model functions and an explicit coupling graph. This allows a crop, water, nutrient, or radiation model to be tested in isolation while the engine tests interaction order and conservation behavior.

A coupling graph is more than a dependency chart. If irrigation changes soil water, soil water affects transpiration, and transpiration changes biomass and yield, the order of updates matters. A water–salinity feedback can form a cycle; the project specifies a one-day lag to make the update semantics explicit. Without an explicit lag or solver, code order can create accidental feedback. A robust engine records pre- and post-state hashes so repeated inputs and a fixed seed can be compared. The run output should include distributions when parameter or weather draws are supplied; a single deterministic run is a scenario, not a certainty statement.

The engine is a composition boundary, not a license to hide assumptions. If a model is unavailable, its capability should be reported and dependent outputs marked unavailable or experimental. A fallback must be named and versioned. Silent substitution changes the scientific meaning of a result.

## UI and agent boundaries

The React application supports maps, forms, charts, document review, and scenario comparison. It may convert units for display and validate obvious form errors, but scientific calculations belong in tested Python services. A browser-side crop-yield equation would create a second implementation that can diverge from the official model and would be hard to reproduce in a batch run. The API contract gives the interface typed, versioned operations while keeping Python as the scientific source of truth.

Agents follow the same rule. An agent may ask a service to compare scenarios or explain a result, but it does not invent irrigation quantities or execute a model from a natural-language guess. Approval and authorization are separate from proposing an action. The user-facing interface must preserve `must_show` limitations such as experimental crop response or missing field data. Streaming an answer does not turn a model prediction into a measurement.

This division also improves accessibility and offline behavior: the interface can cache forms and show queued work, but it must label a queued action as pending until the service accepts it. A client-side preview can be helpful for drawing or unit entry, yet the server remains authoritative for geometry and scientific validation. Agents should return references to the service outputs they used, including model and run identifiers, so a human can inspect the same result rather than trust a free-form explanation.

## Alternatives and trade-offs

| Choice | Strength | Cost or failure mode | Fit here |
|---|---|---|---|
| Single monolithic web application | Fast initial wiring | UI, persistence, and science become coupled; hard to reproduce kernels | Poor for research-grade numerical work |
| Pure microservices from day one | Independent scaling and deployment | Network, schema, and operations complexity before workload is known | Too much for a small pilot |
| Modular Python monolith with API and worker boundaries | Simple local deployment; clear module contracts; easy pure-kernel tests | Requires discipline to prevent cross-package imports | Current practical foundation |
| Browser-only scientific logic | Immediate interactive response | Duplicate equations; weak reproducibility and hidden unit drift | Avoid for authoritative science |
| Direct ORM use inside every route | Low boilerplate at first | Makes persistence and business rules inseparable | Keep behind repositories/services |

The modular monolith can later split a genuinely heavy worker or provider into a separate process without changing domain meanings. That future move depends on stable contracts and serialized inputs, not on creating many deployable containers now. A well-defined module boundary is useful even if both sides run in one process.

## A request trace you can reproduce

1. A user draws or imports a plot boundary in the planner.
2. The frontend sends GeoJSON and a property identifier to a versioned API route.
3. The API authenticates the principal, checks property access, validates the request, and invokes the plot service.
4. The GIS adapter validates polygon topology and transforms coordinates from EPSG:4326 into a suitable local projected CRS before computing area.
5. A repository persists the property/plot association and geometry through SQLAlchemy/PostGIS.
6. The response serializes a stable plot identifier, geometry, computed metrics, and provenance needed by the client.
7. A later simulation request refers to that identifier and creates a durable job with an input hash and model metadata.
8. A worker loads the relevant state, calls Python scientific services, stores a simulation artifact, and exposes progress/result through a job endpoint.

At each arrow, ask what can fail. Authentication can expire; geometry can be invalid; a database can be down; an input can be missing; a model can reject an out-of-range parameter; a worker can restart. Good interfaces define the failure response and the retry behavior. A UI loading spinner cannot substitute for a durable job state.

## Novelty, limitations, and current evidence

The architectural contribution is the explicit attempt to make a small-property twin cross-domain and evidence-aware. Arbitrary geometries, provenance-bearing measurements, layered parameter resolution, an injected state engine, and a durable job path provide seams for later calibration and optimization. These are architectural foundations rather than novel scientific equations. The project should not claim that modularity itself demonstrates accurate yield or water predictions.

A modular monolith can still become tightly coupled if services import database models directly, if route handlers run long jobs, or if provider responses are stored without source metadata. Keeping Python at the center also does not automatically make the product scalable: database indexes, job concurrency, rate limiting, data retention, and observability require measured operational work. The demo uses explicit illustrative responses in some UI paths and a fake LLM provider; those are marked as demo and must not be confused with real provider or agent behavior. API tests and desktop/mobile tests are software evidence. Scientific validation still needs independent field observations and season-blocked evaluation.

## Build-yourself exercise

Create a one-page architecture trace for `POST /plots`. Use `rg` to find the route, frontend call, service method, repository method, ORM model, migration, and test. For each layer, write the input and output type or serialized shape. Then answer: where is the user's plot geometry transformed; which CRS is used; which operation computes area; how does the test ensure the database is real PostGIS; what happens if the property does not exist; and which field identifies source provenance? Do not infer an answer from a method name: open the implementation and the assertion. Finish with one proposed boundary improvement, such as moving a route-level rule into a service contract, and explain what test would protect it. This exercise is intentionally review-oriented; it changes no application code and introduces no duplicate geometry or crop calculation.

Save the trace in a small table with columns for layer, source path, input, output, failure behavior, and test. If a link is absent, write “not located” rather than guessing; that is a useful architecture finding. Repeat the exercise for a document upload and compare where privacy consent, extraction confidence, and human confirmation enter the path. This makes the same architecture useful for both quantitative records and farmer-provided documents.

## Common mistakes

- Treating package folders as proof that the promised capability is integrated.
- Computing area directly from longitude and latitude degrees.
- Assuming database persistence means a record is measured or scientifically validated.
- Putting a scientific equation in React for convenience and forgetting the Python reference path.
- Running a long simulation in the request process and losing it on a web restart.
- Using a mock database for a claim about PostGIS geometry or migrations.
- Returning a generic success response when an adapter, authorization layer, or provider is not configured.
- Treating an API response model as a scientific validation result.

A subtler mistake is to trust a successful HTTP status without checking the response body and persisted row. Another is to treat a generated OpenAPI document as proof that the underlying service exists: the schema can describe an endpoint whose adapter returns a configuration error. Finally, changing a Pydantic schema without a migration or compatibility test can break stored records even though unit construction still passes. Each claim should be checked at its boundary.

## Key takeaways

- Keep scientific kernels independent of UI, HTTP, provider, and persistence details.
- Use property and plot identities as stable links across observations, actions, and simulations.
- Transform geographic geometry explicitly before metric calculations.
- Make long work durable, idempotent, versioned, and resumable through a worker boundary.
- Preserve provenance and distinguish observations, estimates, predictions, and simulated finance in storage.
- A real PostGIS test is required for spatial database claims; a unit test covers only its own boundary.
- Agents and UI call tested services; neither calculates authoritative science.
- The current application has runnable integrated paths, but adapters and field validation have explicit limits.

These principles are useful when reviewing a pull request: ask which layer owns the behavior, whether it is exercised at the correct boundary, and how a failure remains visible. If a change adds a second implementation of an equation, moves personal data into logs, or makes a long task depend on one process lifetime, the architecture has lost an important invariant even if the screen looks correct.

## Study questions

1. Why should a crop model not import a FastAPI request object or a React component?
2. What is the difference between a domain entity and a persistence model?
3. Why must plot area be computed after projection rather than directly from degrees?
4. Which metadata should a durable simulation job preserve for reproducibility?
5. How does an explicit coupling graph help with a cyclic water–salinity dependency?
6. Why is a PostGIS integration test stronger than a SQLite test for a spatial claim?
7. Give an example of an API request that is structurally valid but semantically unauthorized or invalid.
8. Which architectural choices are foundations, and which would require field evidence before becoming product claims?

Answers are in Appendix E1. Chapter 3 begins the crop-model primer and introduces the state variables that pass through these architectural seams.

## Source notes

This chapter follows the current repository mapping in `docs/spec_to_repo_map.md`, the domain contracts in `farm_twin/domain/property_plot.py`, API routes and middleware in `farm_twin/api/routers.py`, service wiring in `farm_twin/runtime_services.py`, the state engine in `farm_twin/state/engine.py`, and the SQLAlchemy/PostGIS repository tests. The architecture requirements originate in the authoritative project specifications under `docs/specs/`; the implementation is cited separately so that requirements and current behavior are not conflated. Code excerpt shown in this chapter is extracted at PDF build time and includes its source hash. The request trace is a teaching example that describes the intended end-to-end flow; route availability and current test coverage should be verified in the listed source and test files. Status and limitations are checked against the current edition report rather than inferred from the package tree.

Some route descriptions are aspirational because the API module includes more than one maturity level; the chapter therefore avoids claiming every listed operation has a fully configured provider. Look at configuration and runtime wiring before relying on a route. Tests provide a second source of behavioral evidence, but they are still limited to the cases and services they exercise. The stated request trace is a workflow model, not a claim that every possible request follows precisely one happy path.

## Further reading

Read `docs/spec_to_repo_map.md` as an index, then inspect `tests/test_persistence_repositories.py`, `tests/test_api.py`, `tests/test_plot_geometry.py`, and the current frontend API client. Compare a pure scientific module with its application service and route. For production system design, study the transactional outbox pattern before splitting workers into another process; for this pilot, the important lesson is to make the job record durable and idempotent even while deployment remains compact. Return to the master reference PDF only where you need the exact state coupling or geometry assumptions that the digest omits.

When reading these sources, note the difference between a test that constructs a domain object, one that invokes an API with dependencies, and one that migrates and queries a real spatial database. Their setup cost and assurance differ. Use the test index to find intended scope, and inspect fixture names to see whether a response is explicitly demo data. This habit will matter when later chapters compare numerical validation with software integration.
