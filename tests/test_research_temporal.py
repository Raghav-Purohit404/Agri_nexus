from datetime import datetime

import pytest

from farm_twin.core.provenance import ValueSource
from farm_twin.research.contracts import EventRevision, EvidenceClass
from farm_twin.research.replay import replay
from farm_twin.research.snapshots import snapshot, save_snapshot
from farm_twin.research.store import EvidenceStore


def event(revision=1, available="2023-05-01T06:00:00+05:30", **changes):
    data = dict(event_id="forecast", revision_id=revision, farm_id="f", plot_id="p", crop_cycle_id="c",
                source_id="synthetic", variable="Tmax", value=35, unit="degC", valid_from="2023-05-03T00:00:00+05:30",
                valid_to="2023-05-04T00:00:00+05:30", forecast_issue_time="2023-05-01T05:00:00+05:30",
                first_available_time=available, ingestion_time=available, revision_time=available,
                evidence_class=EvidenceClass.FORECAST, provenance=ValueSource.IMPORTED,
                data_quality="synthetic", consent_scope="research")
    return EventRevision.model_validate(data | changes)


def test_late_revision_and_outcome_do_not_change_snapshot(tmp_path):
    cut = datetime.fromisoformat("2023-05-01T08:00:00+05:30")
    kwargs = dict(as_of=cut, farm_id="f", split_id="year", transform_hash="v1", consent_scope="research")
    first = snapshot([event()], **kwargs)
    late = event(2, "2023-05-01T09:00:00+05:30", value=37)
    truth = event(event_id="truth", evidence_class=EvidenceClass.OUTCOME)
    assert snapshot([late, truth, event()], **kwargs).content_hash == first.content_hash
    assert save_snapshot(first, tmp_path) == save_snapshot(first, tmp_path)


def test_conflicting_revision_and_missing():
    with pytest.raises(ValueError):
        event(value=None)
    with pytest.raises(ValueError):
        event(available="2023-05-01T06:00:00")
    with pytest.raises(ValueError):
        event(evidence_class=EvidenceClass.OUTCOME, provenance=ValueSource.MODEL_PREDICTED)
    with pytest.raises(ValueError):
        snapshot([event(), event(value=36)], as_of=datetime.fromisoformat("2023-05-01T08:00:00+05:30"),
                 farm_id="f", split_id="s", transform_hash="v", consent_scope="research")


def test_late_ingestion_is_not_historical_evidence():
    cut = datetime.fromisoformat("2023-05-01T08:00:00+05:30")
    late = event(ingestion_time="2023-05-01T10:00:00+05:30")
    result = snapshot([late], as_of=cut, farm_id="f", split_id="s", transform_hash="v", consent_scope="research")
    assert not result.events


def test_replay_commits_before_truth_and_resumes(tmp_path):
    store = EvidenceStore(tmp_path / "vault.sqlite")
    store.append([event(), event()])
    calls = []
    def outcome(i):
        assert store.db.execute("SELECT count(*) FROM decisions").fetchone()[0] == 2
        calls.append(i)
        return i
    cuts = [datetime.fromisoformat(f"2023-05-01T{h:02}:00:00+05:30") for h in (8, 9)]
    args = dict(run="r", cutoffs=cuts, farm_id="f", scope="research", split_id="s", transform_hash="v",
                policy=lambda s: str(len(s.events)), outcome=outcome)
    assert replay(store, **args) == [("1", 0), ("1", 1)]
    assert replay(store, **args) == [("1", 0), ("1", 1)]
    assert calls == [0, 1, 0, 1]
    store.close()
