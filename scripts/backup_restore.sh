#!/usr/bin/env bash
set -euo pipefail

action="${1:-backup}"
container="${FARM_TWIN_PG_CONTAINER:-farm_twin_postgis}"
source_db="${FARM_TWIN_SOURCE_DATABASE:-farm_twin}"

case "$action" in
  backup)
    output="${2:-backups/farm_twin-$(date -u +%Y%m%d-%H%M%S).dump}"
    mkdir -p "$(dirname "$output")"
    if [[ -e "$output" ]]; then echo "Refusing to overwrite backup: $output" >&2; exit 2; fi
    remote="/tmp/farm-twin-$(python3 -c 'import uuid; print(uuid.uuid4().hex)').dump"
    docker exec "$container" pg_dump -U farm_twin -d "$source_db" -Fc -f "$remote"
    docker cp "$container:$remote" "$output"
    docker exec "$container" rm -f "$remote"
    echo "Backup created: $output"
    ;;
  restore)
    backup="${2:?Usage: $0 restore BACKUP_FILE NEW_DATABASE}"
    target="${3:?Usage: $0 restore BACKUP_FILE NEW_DATABASE}"
    [[ -f "$backup" ]] || { echo "Backup file not found: $backup" >&2; exit 2; }
    [[ "$target" =~ ^[a-zA-Z_][a-zA-Z0-9_]{0,62}$ ]] || { echo 'Restore database name must use only letters, digits, and underscores.' >&2; exit 2; }
    [[ "$target" != "$source_db" ]] || { echo 'Restore target must differ from source database.' >&2; exit 2; }
    exists="$(docker exec "$container" psql -U farm_twin -d postgres -tAc "SELECT 1 FROM pg_database WHERE datname='$target'")"
    [[ "$exists" != "1" ]] || { echo "Refusing to overwrite existing database: $target" >&2; exit 2; }
    remote="/tmp/farm-twin-restore-$(python3 -c 'import uuid; print(uuid.uuid4().hex)').dump"
    docker cp "$backup" "$container:$remote"
    docker exec "$container" createdb -U farm_twin "$target"
    docker exec "$container" pg_restore -U farm_twin -d "$target" --no-owner --exit-on-error "$remote"
    count="$(docker exec "$container" psql -U farm_twin -d "$target" -tAc "SELECT count(*) FROM information_schema.tables WHERE table_schema NOT IN ('pg_catalog','information_schema')")"
    docker exec "$container" rm -f "$remote"
    (( count > 0 )) || { echo 'Restore completed but no user tables were found.' >&2; exit 1; }
    echo "Restore verified: database=$target tables=$count"
    ;;
  *) echo "Usage: $0 [backup [OUTPUT_FILE] | restore BACKUP_FILE NEW_DATABASE]" >&2; exit 2 ;;
esac
