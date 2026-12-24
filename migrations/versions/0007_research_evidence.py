"""Add append-only research evidence and execution records.

Revision: 0007_research_evidence
"""
from alembic import op

revision = "0007_research_evidence"
down_revision = "0006_privacy_tombstones"
branch_labels = None
depends_on = None

DDL = ['CREATE TABLE research_dataset (\n'
 '\tid UUID NOT NULL, \n'
 '\tname TEXT NOT NULL, \n'
 '\tcreated_at TIMESTAMP WITH TIME ZONE NOT NULL, \n'
 '\tschema_version INTEGER NOT NULL, \n'
 '\tPRIMARY KEY (id)\n'
 ')',
 'CREATE TABLE research_execution (\n'
 '\tid UUID NOT NULL, \n'
 '\tdataset_id UUID NOT NULL, \n'
 '\tprotocol_hash VARCHAR(64) NOT NULL, \n'
 '\tseed INTEGER NOT NULL, \n'
 '\tstate VARCHAR(32) NOT NULL, \n'
 '\tcompleted INTEGER NOT NULL, \n'
 '\ttotal INTEGER NOT NULL, \n'
 '\tcheckpoint_hash VARCHAR(64), \n'
 '\tupdated_at TIMESTAMP WITH TIME ZONE NOT NULL, \n'
 '\tPRIMARY KEY (id), \n'
 '\tCHECK (completed >= 0 AND total >= completed), \n'
 '\tCHECK (state IN '
 "('PENDING','QUEUED','RUNNING','CHECKPOINTED','CANCEL_REQUESTED','CANCELLED','FAILED','COMPLETED','INSUFFICIENT_EVIDENCE')), \n"
 '\tFOREIGN KEY(dataset_id) REFERENCES research_dataset (id)\n'
 ')',
 'CREATE TABLE research_revision (\n'
 '\tdataset_id UUID NOT NULL, \n'
 '\tevent_id TEXT NOT NULL, \n'
 '\trevision INTEGER NOT NULL, \n'
 '\tfarm_id TEXT NOT NULL, \n'
 '\tplot_id TEXT NOT NULL, \n'
 '\tsource_id TEXT NOT NULL, \n'
 '\tvariable TEXT NOT NULL, \n'
 '\tevidence_class VARCHAR(20) NOT NULL, \n'
 '\tprovenance VARCHAR(24) NOT NULL, \n'
 '\tvalue FLOAT, \n'
 '\tunit TEXT NOT NULL, \n'
 '\tvalid_from TIMESTAMP WITH TIME ZONE NOT NULL, \n'
 '\tvalid_to TIMESTAMP WITH TIME ZONE NOT NULL, \n'
 '\tobserved_at TIMESTAMP WITH TIME ZONE, \n'
 '\tissued_at TIMESTAMP WITH TIME ZONE, \n'
 '\tavailable_at TIMESTAMP WITH TIME ZONE NOT NULL, \n'
 '\tingested_at TIMESTAMP WITH TIME ZONE NOT NULL, \n'
 '\trevised_at TIMESTAMP WITH TIME ZONE NOT NULL, \n'
 '\tconsent_scope TEXT NOT NULL, \n'
 '\tdigest VARCHAR(64) NOT NULL, \n'
 '\tdetails JSONB NOT NULL, \n'
 '\tPRIMARY KEY (dataset_id, event_id, revision), \n'
 '\tCHECK (revision > 0), \n'
 '\tCHECK (valid_to >= valid_from AND ingested_at >= available_at AND ingested_at >= '
 'revised_at), \n'
 "\tCHECK ((value IS NULL) = (provenance = 'MISSING')), \n"
 '\tFOREIGN KEY(dataset_id) REFERENCES research_dataset (id)\n'
 ')',
 'CREATE INDEX ix_research_asof ON research_revision (dataset_id, farm_id, consent_scope, '
 'available_at)',
 'CREATE TABLE research_snapshot (\n'
 '\tdataset_id UUID NOT NULL, \n'
 '\tdigest VARCHAR(64) NOT NULL, \n'
 '\tas_of TIMESTAMP WITH TIME ZONE NOT NULL, \n'
 '\tmanifest JSONB NOT NULL, \n'
 '\tPRIMARY KEY (dataset_id, digest), \n'
 '\tFOREIGN KEY(dataset_id) REFERENCES research_dataset (id)\n'
 ')',
 'CREATE TABLE research_artifact (\n'
 '\texecution_id UUID NOT NULL, \n'
 '\tname TEXT NOT NULL, \n'
 '\tdigest VARCHAR(64) NOT NULL, \n'
 '\tmedia_type TEXT NOT NULL, \n'
 '\turi TEXT NOT NULL, \n'
 '\tPRIMARY KEY (execution_id, name), \n'
 '\tFOREIGN KEY(execution_id) REFERENCES research_execution (id)\n'
 ')',
 'CREATE TABLE research_decision (\n'
 '\texecution_id UUID NOT NULL, \n'
 '\tstep INTEGER NOT NULL, \n'
 '\tsnapshot_digest VARCHAR(64) NOT NULL, \n'
 '\taction TEXT NOT NULL, \n'
 '\tdigest VARCHAR(64) NOT NULL, \n'
 '\tPRIMARY KEY (execution_id, step), \n'
 '\tFOREIGN KEY(execution_id) REFERENCES research_execution (id)\n'
 ')',
 'CREATE TABLE research_outcome (\n'
 '\texecution_id UUID NOT NULL, \n'
 '\tstep INTEGER NOT NULL, \n'
 '\tavailable_at TIMESTAMP WITH TIME ZONE NOT NULL, \n'
 '\tevidence_class VARCHAR(24) NOT NULL, \n'
 '\tvalue FLOAT, \n'
 '\tsource TEXT NOT NULL, \n'
 '\tdigest VARCHAR(64) NOT NULL, \n'
 '\tPRIMARY KEY (execution_id, step), \n'
 "\tCHECK (evidence_class IN ('evaluation', 'synthetic')), \n"
 '\tFOREIGN KEY(execution_id) REFERENCES research_execution (id)\n'
 ')',
 'CREATE TABLE research_snapshot_member (\n'
 '\tdataset_id UUID NOT NULL, \n'
 '\tsnapshot_digest VARCHAR(64) NOT NULL, \n'
 '\tevent_id TEXT NOT NULL, \n'
 '\trevision INTEGER NOT NULL, \n'
 '\tPRIMARY KEY (dataset_id, snapshot_digest, event_id), \n'
 '\tFOREIGN KEY(dataset_id, snapshot_digest) REFERENCES research_snapshot (dataset_id, digest), \n'
 '\tFOREIGN KEY(dataset_id, event_id, revision) REFERENCES research_revision (dataset_id, '
 'event_id, revision)\n'
 ')',
 'CREATE FUNCTION research_immutable() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN RAISE '
 "EXCEPTION 'research records are append only'; END $$",
 'CREATE TRIGGER immutable_research_revision BEFORE UPDATE OR DELETE ON research_revision FOR EACH '
 'ROW EXECUTE FUNCTION research_immutable()',
 'CREATE TRIGGER immutable_research_snapshot BEFORE UPDATE OR DELETE ON research_snapshot FOR EACH '
 'ROW EXECUTE FUNCTION research_immutable()',
 'CREATE TRIGGER immutable_research_snapshot_member BEFORE UPDATE OR DELETE ON '
 'research_snapshot_member FOR EACH ROW EXECUTE FUNCTION research_immutable()',
 'CREATE TRIGGER immutable_research_decision BEFORE UPDATE OR DELETE ON research_decision FOR EACH '
 'ROW EXECUTE FUNCTION research_immutable()',
 'CREATE TRIGGER immutable_research_outcome BEFORE UPDATE OR DELETE ON research_outcome FOR EACH '
 'ROW EXECUTE FUNCTION research_immutable()',
 'CREATE TRIGGER immutable_research_artifact BEFORE UPDATE OR DELETE ON research_artifact FOR EACH '
 'ROW EXECUTE FUNCTION research_immutable()']


def upgrade() -> None:
    for statement in DDL:
        op.execute(statement)

def downgrade() -> None:
    from sqlalchemy import text
    connection = op.get_bind()
    names = ("research_artifact", "research_outcome", "research_decision", "research_execution",
             "research_snapshot_member", "research_snapshot", "research_revision", "research_dataset")
    for name in names:
        if connection.execute(text(f"SELECT count(*) FROM {name}")).scalar_one():
            raise RuntimeError("Archive research records before removing the schema")
    for name in names:
        op.drop_table(name)
    op.execute("DROP FUNCTION research_immutable()")
