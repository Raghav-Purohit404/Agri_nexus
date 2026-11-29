"""docs/runbooks/restore.md

Placeholder restore runbook.

1. Run `pg_restore` against the backup file.
2. Verify that key tables (`farm`, `plot`, `state`) contain expected rows.
3. Run healthchecks.
"""