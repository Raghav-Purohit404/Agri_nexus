# Research architecture

The existing FastAPI service owns application identity, idempotency and PostgreSQL job submission. The existing worker dispatches research jobs. The browser calls these services and displays research-only results.

    Browser -> FastAPI -> dataset owner check -> ResearchRepository -> PostGIS
                                                        |
                                                 as-of snapshot
                                                        |
                                                 decision ledger
                                                        |
                                               evaluation interface

    Execution API -> PostgreSQL job queue -> worker -> checkpoint transaction
                                                    -> completion / cancellation

The database contains research datasets, revisions, snapshots, snapshot membership, executions, decisions, outcomes and artifact references. Revision payloads retain additional source metadata. Database triggers reject changes to immutable records. The outcome repository is a separate application interface. Separate database roles and deployment credentials for prediction and evaluation are still required for a strict isolation boundary.

Migrations 0007 and 0008 add the research schema and dataset ownership. Migration 0007 refuses downgrade when research records exist. The older SQLite store remains available for offline use. The execution worker currently runs a deterministic synthetic heat task in bounded chunks. Full scientific job dispatch and persistent model artifacts are pending.
