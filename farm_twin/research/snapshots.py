"""As-of selection and immutable content-addressed snapshots."""
from datetime import datetime
from pathlib import Path
import json

from pydantic import BaseModel, ConfigDict

from farm_twin.research.contracts import EventRevision, EvidenceClass, digest


class Snapshot(BaseModel):
    model_config = ConfigDict(frozen=True)
    as_of: datetime
    farm_id: str
    split_id: str
    transform_hash: str
    events: tuple[EventRevision, ...]

    @property
    def content_hash(self) -> str:
        return digest(self.model_dump(mode="json"))


def snapshot(events: list[EventRevision], *, as_of: datetime, farm_id: str, split_id: str,
             transform_hash: str, consent_scope: str) -> Snapshot:
    if as_of.utcoffset() is None:
        raise ValueError("as_of must include a timezone")
    selected: dict[str, EventRevision] = {}
    seen: dict[tuple[str, int], str] = {}
    for event in events:
        key = (event.event_id, event.revision_id)
        previous = seen.setdefault(key, event.integrity_digest)
        if previous != event.integrity_digest:
            raise ValueError("conflicting immutable revision")
        if (event.farm_id != farm_id or event.consent_scope != consent_scope
                or event.evidence_class in {EvidenceClass.OUTCOME, EvidenceClass.SIMULATION}
                or event.first_available_time > as_of or event.revision_time > as_of
                or event.ingestion_time > as_of):
            continue
        clock = event.forecast_issue_time if event.evidence_class == EvidenceClass.FORECAST else event.observation_time
        if clock is None or clock > as_of:
            continue
        if event.event_id not in selected or event.revision_id > selected[event.event_id].revision_id:
            selected[event.event_id] = event
    return Snapshot(as_of=as_of, farm_id=farm_id, split_id=split_id, transform_hash=transform_hash,
                    events=tuple(selected[k] for k in sorted(selected)))


def save_snapshot(value: Snapshot, directory: Path) -> Path:
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"{value.content_hash}.json"
    data = json.dumps(value.model_dump(mode="json"), sort_keys=True, separators=(",", ":"))
    try:
        with path.open("x", encoding="utf8") as stream:
            stream.write(data)
    except FileExistsError:
        if path.read_text(encoding="utf8") != data:
            raise ValueError("snapshot content mismatch") from None
    return path
