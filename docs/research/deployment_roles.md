# Research database roles

The local demo defaults to the application database account. A deployment that
requires prediction and evaluation separation must provision separate PostgreSQL
login roles and credentials. The application account must not be used for
prediction. Run the following steps after applying Alembic migrations.

1. Have the database operator create two distinct unprivileged LOGIN roles.
   They must have no role memberships, ownership of the application schema or
   its tables, or superuser, role creation, database creation, replication or
   bypass-RLS privileges. Supply credentials through the secret manager.
2. In a deployment shell, set `FARM_TWIN_ROLE_ADMIN_DB_URL` to the schema-owner
   connection URL. Run the command below with the actual role names and schema.
   The command applies grants in a transaction. Remove the admin URL from the
   runtime environment afterwards.

```powershell
python tools/configure_research_roles.py --schema public --prediction-role ft_prediction --evaluation-role ft_evaluation
```

3. Configure `FARM_TWIN_PREDICTION_DB_URL` and
   `FARM_TWIN_EVALUATION_DB_URL` separately. Set
   `FARM_TWIN_RESEARCH_SCHEMA` if the schema is not public. Set
   `FARM_TWIN_REQUIRE_RESEARCH_ROLE=1` on workers to reject missing prediction
   credentials. Configured accounts are checked on startup.
4. The evaluator can use `research_sessions("evaluation")` from
   `farm_twin.runtime_services` with `EvaluationRepository` in its separate
   process. Do not provide evaluation credentials to prediction workers.

Prediction can read policy-visible research tables, append decisions and
artifacts, and update execution state. It cannot read or write outcomes.
Evaluation can read decisions, executions and outcomes and append outcomes.
The restricted worker checks its current queue lease through a narrowly scoped
security-definer function. The database owner remains privileged. Review
existing grants, default privileges, network access and credential rotation as
part of deployment. Local tests exercise the grants on isolated PostGIS schemas.
