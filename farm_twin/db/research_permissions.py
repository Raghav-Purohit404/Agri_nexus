"""Explicit PostgreSQL privilege setup for separate research service accounts."""
import re

from sqlalchemy import Connection, Engine, text

TABLES = ("research_dataset", "research_revision", "research_snapshot", "research_snapshot_member",
          "research_execution", "research_decision", "research_outcome", "research_artifact")


def identifier(value: str) -> str:
    if not re.fullmatch(r"[a-z_][a-z0-9_]{0,62}", value):
        raise ValueError("invalid PostgreSQL identifier")
    return f'"{value}"'


def verify_research_account(engine: Engine, *, schema: str, kind: str) -> None:
    """Fail startup when a configured service account can cross the evidence boundary."""
    with engine.connect() as conn:
        verify_research_connection(conn, schema=schema, kind=kind)


def verify_research_connection(conn: Connection, *, schema: str, kind: str) -> None:
    """Verify the active connection's effective research privileges."""
    namespace = identifier(schema)
    if kind not in {"prediction", "evaluation"}:
        raise ValueError("unknown research account kind")
    elevated = conn.scalar(text("""
        SELECT r.rolsuper OR r.rolcreaterole OR r.rolcreatedb OR r.rolreplication OR r.rolbypassrls OR
               EXISTS (SELECT 1 FROM pg_auth_members m WHERE m.member = r.oid) OR
               EXISTS (SELECT 1 FROM pg_namespace n WHERE n.nspname = :schema AND n.nspowner = r.oid) OR
               EXISTS (SELECT 1 FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
                       WHERE n.nspname = :schema AND c.relowner = r.oid)
        FROM pg_roles r WHERE r.rolname = current_user
    """), {"schema": schema})
    if elevated is not False:
        raise ValueError("research account must be unprivileged and must not own the schema or tables")
    outcome_read = conn.scalar(text("SELECT has_table_privilege(current_user, :table, 'SELECT')"),
                               {"table": f"{namespace}.research_outcome"})
    if bool(outcome_read) != (kind == "evaluation"):
        raise ValueError("research outcome access does not match account kind")
    forbidden = (
        [("research_outcome", "SELECT,INSERT,UPDATE,DELETE,TRUNCATE,REFERENCES,TRIGGER")]
        if kind == "prediction" else
        [(table, "INSERT,UPDATE,DELETE,TRUNCATE,REFERENCES,TRIGGER")
         for table in TABLES if table != "research_outcome"] +
        [("research_outcome", "UPDATE,DELETE,TRUNCATE,REFERENCES,TRIGGER")]
    )
    for table, privileges in forbidden:
        if conn.scalar(text("SELECT has_table_privilege(current_user, :table, :privileges)"),
                       {"table": f"{namespace}.{table}", "privileges": privileges}):
            raise ValueError(f"research account has forbidden privileges on {table}")
    if kind == "prediction":
        can_execute = conn.scalar(text("SELECT has_function_privilege(current_user, :fn, 'EXECUTE')"),
                                  {"fn": f"{namespace}.research_claim_valid(uuid,integer)"})
        if not can_execute:
            raise ValueError("prediction account cannot verify research leases")

def grant_research_roles(conn: Connection, *, schema: str, prediction_role: str, evaluation_role: str) -> None:
    """Run as the schema owner in an explicit deployment transaction. Roles must already exist."""
    if prediction_role == evaluation_role:
        raise ValueError("prediction and evaluation roles must differ")
    namespace = identifier(schema)
    prediction, evaluation = identifier(prediction_role), identifier(evaluation_role)
    for role in (prediction_role, evaluation_role):
        row = conn.execute(text("""
            SELECT r.rolsuper OR r.rolcreaterole OR r.rolcreatedb OR r.rolreplication OR r.rolbypassrls OR
                   EXISTS (SELECT 1 FROM pg_auth_members m WHERE m.member = r.oid) OR
                   EXISTS (SELECT 1 FROM pg_namespace n WHERE n.nspname = :schema AND n.nspowner = r.oid) OR
                   EXISTS (SELECT 1 FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
                           WHERE n.nspname = :schema AND c.relowner = r.oid)
            FROM pg_roles r WHERE r.rolname = :role
        """), {"schema": schema, "role": role}).scalar_one_or_none()
        if row is None or row:
            raise ValueError("research roles must exist and have no elevated privileges, memberships or ownership")
    tables = ", ".join(f"{namespace}.{identifier(t)}" for t in TABLES)
    conn.execute(text(f"REVOKE ALL PRIVILEGES ON TABLE {tables} FROM PUBLIC, {prediction}, {evaluation}"))
    conn.execute(text(f"GRANT USAGE ON SCHEMA {namespace} TO {prediction}, {evaluation}"))
    readable = ", ".join(f"{namespace}.{identifier(t)}" for t in TABLES if t != "research_outcome")
    conn.execute(text(f"GRANT SELECT ON TABLE {readable} TO {prediction}"))
    conn.execute(text(f"GRANT UPDATE ON TABLE {namespace}.research_execution TO {prediction}"))
    conn.execute(text(f"GRANT INSERT ON TABLE {namespace}.research_decision, {namespace}.research_artifact TO {prediction}"))
    conn.execute(text(f"GRANT SELECT ON TABLE {namespace}.research_execution, {namespace}.research_decision, "
                      f"{namespace}.research_outcome TO {evaluation}"))
    conn.execute(text(f"GRANT INSERT ON TABLE {namespace}.research_outcome TO {evaluation}"))
    # The restricted worker can verify and lock its lease without access to other jobs.
    function = f"{namespace}.research_claim_valid(uuid, integer)"
    conn.execute(text(f"""
        CREATE OR REPLACE FUNCTION {namespace}.research_claim_valid(p_id uuid, p_attempt integer)
        RETURNS boolean LANGUAGE sql SECURITY DEFINER SET search_path = pg_catalog AS $$
          SELECT EXISTS (SELECT 1 FROM {namespace}.async_job
                         WHERE id = p_id AND attempts = p_attempt AND status = 'RUNNING'
                           AND lease_expires_at > clock_timestamp() FOR UPDATE)
        $$
    """))
    conn.execute(text(f"REVOKE ALL ON FUNCTION {function} FROM PUBLIC, {evaluation}"))
    conn.execute(text(f"GRANT EXECUTE ON FUNCTION {function} TO {prediction}"))
