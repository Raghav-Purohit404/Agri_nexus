"""Durable mlops, consent, offline queue, and agent checkpoint state."""

from alembic import op

revision = "0002_mlops_consent_persistence"
down_revision = "0001_initial_schema"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("""
    CREATE TABLE model_registry_event (
      model_id text NOT NULL, sequence integer NOT NULL, action text NOT NULL, state text NOT NULL,
      decision jsonb, created_at timestamptz NOT NULL DEFAULT now(), PRIMARY KEY(model_id, sequence));
    CREATE TABLE feature_record (
      id uuid PRIMARY KEY, entity_id text NOT NULL, name text NOT NULL, value jsonb NOT NULL,
      available_at timestamptz NOT NULL, provenance text NOT NULL);
    CREATE INDEX feature_entity_available_idx ON feature_record(entity_id, available_at);
    CREATE TABLE learning_ledger (
      id uuid PRIMARY KEY, recommendation_id text NOT NULL, prediction_id text NOT NULL,
      intervention_id text NOT NULL, outcome_id text NOT NULL, z double precision NOT NULL,
      pit double precision NOT NULL CHECK (pit >= 0 AND pit <= 1), in90 boolean NOT NULL,
      model_error double precision NOT NULL, created_at timestamptz NOT NULL DEFAULT now());
    CREATE TABLE consent_event (
      id uuid PRIMARY KEY, user_id text NOT NULL, purpose text NOT NULL, granted boolean NOT NULL,
      recorded_at timestamptz NOT NULL DEFAULT now());
    CREATE TABLE user_data (
      user_id text NOT NULL, key text NOT NULL, value jsonb NOT NULL, updated_at timestamptz NOT NULL DEFAULT now(),
      PRIMARY KEY(user_id, key));
    CREATE TABLE user_data_tombstone (
      user_id text PRIMARY KEY, deleted_at timestamptz NOT NULL DEFAULT now());
    CREATE TABLE offline_queue (
      id uuid PRIMARY KEY, kind text NOT NULL, payload jsonb NOT NULL, idempotency_key text NOT NULL UNIQUE,
      status text NOT NULL DEFAULT 'pending' CHECK(status IN ('pending','retry','sent')),
      attempts integer NOT NULL DEFAULT 0 CHECK(attempts >= 0), last_error text,
      created_at timestamptz NOT NULL DEFAULT now());
    CREATE INDEX offline_queue_pending_idx ON offline_queue(created_at) WHERE status IN ('pending','retry');
    CREATE TABLE agent_checkpoint (
      thread_id text NOT NULL, checkpoint_id text NOT NULL, checkpoint jsonb NOT NULL,
      metadata jsonb NOT NULL DEFAULT '{}'::jsonb, created_at timestamptz NOT NULL DEFAULT now(),
      PRIMARY KEY(thread_id, checkpoint_id));
    CREATE FUNCTION reject_immutable_mutation() RETURNS trigger AS $$
    BEGIN RAISE EXCEPTION '% is append-only', TG_TABLE_NAME; END;
    $$ LANGUAGE plpgsql;
    CREATE TRIGGER model_registry_event_append_only BEFORE UPDATE OR DELETE ON model_registry_event
      FOR EACH ROW EXECUTE FUNCTION reject_immutable_mutation();
    CREATE TRIGGER feature_record_append_only BEFORE UPDATE OR DELETE ON feature_record
      FOR EACH ROW EXECUTE FUNCTION reject_immutable_mutation();
    CREATE TRIGGER learning_ledger_append_only BEFORE UPDATE OR DELETE ON learning_ledger
      FOR EACH ROW EXECUTE FUNCTION reject_immutable_mutation();
    CREATE TRIGGER consent_event_append_only BEFORE UPDATE OR DELETE ON consent_event
      FOR EACH ROW EXECUTE FUNCTION reject_immutable_mutation();
    CREATE TRIGGER user_data_tombstone_append_only BEFORE UPDATE OR DELETE ON user_data_tombstone
      FOR EACH ROW EXECUTE FUNCTION reject_immutable_mutation();
    CREATE TRIGGER agent_checkpoint_append_only BEFORE UPDATE OR DELETE ON agent_checkpoint
      FOR EACH ROW EXECUTE FUNCTION reject_immutable_mutation();
    """)


def downgrade() -> None:
    op.execute("""
    DROP TRIGGER IF EXISTS agent_checkpoint_append_only ON agent_checkpoint;
    DROP TRIGGER IF EXISTS user_data_tombstone_append_only ON user_data_tombstone;
    DROP TRIGGER IF EXISTS consent_event_append_only ON consent_event;
    DROP TRIGGER IF EXISTS learning_ledger_append_only ON learning_ledger;
    DROP TRIGGER IF EXISTS feature_record_append_only ON feature_record;
    DROP TRIGGER IF EXISTS model_registry_event_append_only ON model_registry_event;
    DROP FUNCTION IF EXISTS reject_immutable_mutation();
    DROP TABLE IF EXISTS agent_checkpoint, offline_queue, user_data_tombstone, user_data,
      consent_event, learning_ledger, feature_record, model_registry_event;
    """)
