"""Append-only local evidence vault and committed decision ledger."""
from pathlib import Path
import sqlite3

from farm_twin.research.contracts import EventRevision, digest
from farm_twin.research.snapshots import Snapshot


class EvidenceStore:
    def __init__(self, path: Path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(path)
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS events (id TEXT, revision INTEGER, body TEXT NOT NULL,
            hash TEXT NOT NULL, PRIMARY KEY(id, revision));
        CREATE TABLE IF NOT EXISTS decisions (run TEXT, step INTEGER, body TEXT NOT NULL,
            hash TEXT NOT NULL, PRIMARY KEY(run, step));
        CREATE TRIGGER IF NOT EXISTS no_event_update BEFORE UPDATE ON events BEGIN SELECT RAISE(ABORT,'immutable'); END;
        CREATE TRIGGER IF NOT EXISTS no_event_delete BEFORE DELETE ON events BEGIN SELECT RAISE(ABORT,'immutable'); END;
        CREATE TRIGGER IF NOT EXISTS no_decision_update BEFORE UPDATE ON decisions BEGIN SELECT RAISE(ABORT,'immutable'); END;
        CREATE TRIGGER IF NOT EXISTS no_decision_delete BEFORE DELETE ON decisions BEGIN SELECT RAISE(ABORT,'immutable'); END;
        """)

    def close(self) -> None:
        self.db.close()

    def append(self, events: list[EventRevision]) -> None:
        with self.db:
            for event in events:
                row = self.db.execute("SELECT hash FROM events WHERE id=? AND revision=?",
                                      (event.event_id, event.revision_id)).fetchone()
                if row:
                    if row[0] != event.integrity_digest:
                        raise ValueError("conflicting immutable revision")
                    continue
                self.db.execute("INSERT INTO events VALUES (?,?,?,?)", (event.event_id, event.revision_id,
                                event.model_dump_json(), event.integrity_digest))

    def events(self) -> list[EventRevision]:
        return [EventRevision.model_validate_json(r[0]) for r in self.db.execute("SELECT body FROM events ORDER BY id,revision")]

    def commit_decision(self, run: str, step: int, state: Snapshot, action: str) -> str:
        body = {"snapshot": state.content_hash, "action": action, "run": run, "step": step}
        h = digest(body)
        import json
        with self.db:
            row = self.db.execute("SELECT hash FROM decisions WHERE run=? AND step=?", (run, step)).fetchone()
            if row and row[0] != h:
                raise ValueError("conflicting committed decision")
            if not row:
                self.db.execute("INSERT INTO decisions VALUES (?,?,?,?)", (run, step, json.dumps(body), h))
        return h

    def verify_decision(self, run: str, step: int, expected_hash: str) -> bool:
        row = self.db.execute("SELECT hash FROM decisions WHERE run=? AND step=?", (run, step)).fetchone()
        return bool(row and row[0] == expected_hash)
