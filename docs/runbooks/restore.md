# Database backup and restore runbook

## Create a backup

Run `./scripts/backup_restore.sh backup` on Linux/macOS or `./scripts/backup_restore.ps1 -Action backup` on Windows. Both use the running `farm_twin_postgis` container and write a custom-format `pg_dump` file under `backups/`. Use protected storage and approved encryption and retention.

## Restore into an isolated database

1. Select a unique target name. The scripts refuse to overwrite an existing database.
2. Run `./scripts/backup_restore.sh restore backups/<dump>.dump farm_twin_restore_check` or `./scripts/backup_restore.ps1 -Action restore -BackupFile backups/<dump>.dump -RestoreDatabase farm_twin_restore_check`.
3. Confirm the restore reports a nonzero table count and inspect expected application tables. A successful `pg_restore` alone is not sufficient.
4. Run migration/status and application read checks against the isolated target before cutover.
5. Keep the original database untouched. Production cutover and cleanup follow the deployment owner's change process.

The scripts create a new database and never drop or overwrite the configured source database. Do not restore an untrusted dump into a shared production cluster.
