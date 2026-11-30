# Persistence ERD

The runtime PostGIS schema is migrated by Alembic. Migrations `0002_mlops_consent_persistence` and `0004_document_ingestion` add durable model governance, consent, checkpoint, and categorized document storage.

```mermaid
erDiagram
    DOCUMENT_UPLOAD {
        uuid id PK
        text owner_id
        uuid property_id FK
        uuid plot_id FK
        text category
        text filename
        char content_sha256
        bytea content_bytes
        bigint byte_size
        text source
        date observation_start
        date observation_end
        text provenance
        text processing_status
        text validation_status
        jsonb metadata
        timestamptz created_at
    }
    MODEL_REGISTRY_EVENT {
        text model_id PK
        int sequence PK
        text action
        text state
        jsonb decision
        timestamptz created_at
    }
    FEATURE_RECORD {
        uuid id PK
        text entity_id
        text name
        jsonb value
        timestamptz available_at
        text provenance
    }
    LEARNING_LEDGER {
        uuid id PK
        text recommendation_id
        text prediction_id
        text intervention_id
        text outcome_id
        float z
        float pit
        bool in90
        float model_error
    }
    CONSENT_EVENT {
        uuid id PK
        text user_id
        text purpose
        bool granted
        timestamptz recorded_at
    }
    USER_DATA {
        text user_id PK
        text key PK
        jsonb value
    }
    USER_DATA_TOMBSTONE {
        text user_id PK
        timestamptz deleted_at
    }
    OFFLINE_QUEUE {
        uuid id PK
        text idempotency_key UK
        text kind
        jsonb payload
        text status
        int attempts
    }
    AGENT_CHECKPOINT {
        text thread_id PK
        text checkpoint_id PK
        jsonb checkpoint
        jsonb metadata
    }
```

The document upload record keeps imported file bytes separate from derived observations; parsers remain pending. The registry, feature, learning, consent, deletion tombstone, and checkpoint records are append-only and protected by database triggers. `user_data` stores the current exportable user payload and is deleted during the privacy erase workflow; the tombstone prevents recreation. Offline queue delivery state is mutable so retry and completion status survive restarts.

`farm_twin.db.mlops_repositories` exposes session-scoped repositories. Callers must inject a SQLAlchemy session configured with `FARM_TWIN_DB__URL`; these repositories do not silently fall back to process memory. The older in-memory domain adapters remain for isolated kernel tests and are not durable production stores. `PostgresCheckpointStore` is the durable storage seam; it is not yet wired as LangGraph's native checkpointer.
