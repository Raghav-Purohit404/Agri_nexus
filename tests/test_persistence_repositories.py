"""Restart-proof repositories exercised against the real PostGIS database."""

from __future__ import annotations

from datetime import datetime, timezone
import os
from uuid import uuid4

from alembic import command
from alembic.config import Config
import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session

from farm_twin.calibration.promotion_gate import PromotionDecision
from farm_twin.db.mlops_repositories import PostgresCheckpointStore
from farm_twin.coach.consent import ConsentLedger
from farm_twin.coach.offline_queue import OfflineQueue
from farm_twin.mlops.feature_store import Feature
from farm_twin.mlops.feedback import LearningLedger
from farm_twin.mlops.feature_store import FeatureStore
from farm_twin.mlops.registry import ModelRegistry


DB_URL = os.environ.get(
    "FARM_TWIN_DB__URL", "postgresql+psycopg://farm_twin:farm_twin_local_dev@localhost:5432/farm_twin"
)


def _database_available() -> bool:
    try:
        engine = create_engine(DB_URL, connect_args={"connect_timeout": 1})
        with engine.connect() as connection:
            return connection.execute(text("SELECT PostGIS_Version()" )).scalar() is not None
    except Exception:
        return False


@pytest.mark.skipif(not _database_available(), reason="requires live PostGIS; run docker compose up -d postgis")
def test_mlops_and_coach_repositories_survive_session_restart() -> None:
    config = Config("alembic.ini")
    config.set_main_option("sqlalchemy.url", DB_URL.replace("%", "%%"))
    command.upgrade(config, "head")
    engine = create_engine(DB_URL, pool_pre_ping=True)
    key = str(uuid4())
    model_id = f"restart-{key}"
    feature = Feature(f"entity-{key}", "soil_water", {"value": 0.21}, datetime(2026, 1, 1, tzinfo=timezone.utc))

    with Session(engine) as first:
        registry = ModelRegistry(first)
        registry.register(model_id)
        registry.promote(model_id, PromotionDecision(True, ()))
        feature_store = FeatureStore(first)
        feature_store.add(feature)
        ledger = LearningLedger(first)
        ledger.record(
            recommendation_id=f"r-{key}", prediction_id=f"p-{key}", intervention_id=f"i-{key}",
            outcome_id=f"o-{key}", observed=12.0, mean=10.0, sd=2.0, pit=0.73,
            lower90=7.0, upper90=13.0,
            attribution={"weather": 0.5, "management": 0.25, "model": 1.25},
        )
        consent = ConsentLedger(first)
        consent.record_consent(f"user-{key}", purpose="farm advice", granted=True)
        consent.add_user_data(f"user-{key}", "diary", {"text": "seeded"})
        queue = OfflineQueue.for_session(first)
        queue_item = queue.enqueue("diary", {"text": "seeded"}, idempotency_key=f"queue-{key}")
        PostgresCheckpointStore(first).put(f"thread-{key}", "c1", {"step": 3}, {"source": "test"})
        first.commit()

    with Session(engine) as restarted:
        assert ModelRegistry(restarted).state(model_id).value == "validated"
        assert FeatureStore(restarted).get_features(feature.entity_id, datetime(2026, 1, 2, tzinfo=timezone.utc)) == [feature]
        assert LearningLedger(restarted).calibration_residuals[-1] == pytest.approx(1.25)
        exported = ConsentLedger(restarted).export_user_data(f"user-{key}")
        assert exported["data"]["diary"] == {"text": "seeded"}
        assert exported["consents"][0]["granted"] is True
        assert OfflineQueue.for_session(restarted).enqueue(
            "diary", {"text": "seeded"}, idempotency_key=f"queue-{key}"
        ).id == queue_item.id
        sent = OfflineQueue.for_session(restarted).flush(lambda *_: None)
        assert len(sent) == 1 and sent[0].status == "sent"
        assert PostgresCheckpointStore(restarted).get(f"thread-{key}", "c1") == {
            "checkpoint": {"step": 3}, "metadata": {"source": "test"}
        }
        ConsentLedger(restarted).delete_user_data(f"user-{key}")
        restarted.commit()

    with Session(engine) as after_delete:
        exported = ConsentLedger(after_delete).export_user_data(f"user-{key}")
        assert exported["data"] == {}
        assert exported["tombstone"]["deleted"] is True
        assert OfflineQueue.for_session(after_delete).items[0].status == "sent"
        with pytest.raises(ValueError, match="deleted"):
            ConsentLedger(after_delete).add_user_data(f"user-{key}", "diary", "resurrect")
        with pytest.raises(Exception, match="append-only"):
            after_delete.execute(text("DELETE FROM feature_record WHERE entity_id=:entity"), {"entity": feature.entity_id})
        after_delete.rollback()
    engine.dispose()
