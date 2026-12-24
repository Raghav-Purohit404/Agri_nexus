"""Stage typed research records from local JSON, CSV or Excel files."""
import csv
from io import StringIO
import json
from pathlib import Path

from farm_twin.research.contracts import EventRevision, digest


def read_events(path: Path) -> tuple[list[EventRevision], str]:
    if path.stat().st_size > 25 * 1024 * 1024:
        raise ValueError("research import exceeds 25 MiB")
    raw = path.read_bytes()
    import hashlib
    source_hash = hashlib.sha256(raw).hexdigest()
    if path.suffix.lower() == ".json":
        rows = json.loads(raw)
    elif path.suffix.lower() == ".csv":
        rows = list(csv.DictReader(StringIO(raw.decode("utf-8-sig"))))
    elif path.suffix.lower() == ".xlsx":
        from openpyxl import load_workbook
        from io import BytesIO
        workbook = load_workbook(BytesIO(raw), read_only=True, data_only=True)
        try:
            iterator = workbook.active.values
            header = next(iterator)
            rows = [dict(zip(header, row)) for row in iterator]
        finally:
            workbook.close()
    else:
        raise ValueError("expected JSON, CSV or XLSX")
    if not isinstance(rows, list) or any(not isinstance(row, dict) for row in rows):
        raise ValueError("expected a list of event records")
    normalized = [{k: (None if v == "" else v) for k, v in row.items()} for row in rows]
    events = [EventRevision.model_validate(row) for row in normalized]
    keys = [(e.event_id, e.revision_id) for e in events]
    if len(keys) != len(set(keys)):
        raise ValueError("duplicate event revisions in import")
    return events, digest({"file_sha256": source_hash, "events": [e.integrity_digest for e in events]})
