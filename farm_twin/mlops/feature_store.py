"""As-of feature retrieval and prediction-time leakage checks."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any


@dataclass(frozen=True)
class Feature:
    entity_id: str
    name: str
    value: Any
    available_at: datetime
    provenance: str = "IMPORTED"


class FeatureStore:
    def __init__(self, session: object | None = None) -> None:
        self._database = None
        if session is not None:
            from farm_twin.db.mlops_repositories import PostgresFeatureStore

            self._database = PostgresFeatureStore(session)  # type: ignore[arg-type]
        self._features: list[Feature] = []

    def add(self, feature: Feature) -> None:
        if self._database is not None:
            self._database.add(feature)
            return
        if feature.available_at.tzinfo is None:
            raise ValueError("available_at must be timezone-aware")
        self._features.append(feature)

    def get_features(self, entity_id: str, as_of: datetime) -> list[Feature]:
        if self._database is not None:
            return self._database.get_features(entity_id, as_of)
        if as_of.tzinfo is None:
            raise ValueError("as_of must be timezone-aware")
        visible = [feature for feature in self._features if feature.entity_id == entity_id and feature.available_at <= as_of]
        leakage_test(visible, as_of)
        return visible


def leakage_test(features: list[Feature], prediction_time: datetime) -> None:
    if prediction_time.tzinfo is None:
        raise ValueError("prediction_time must be timezone-aware")
    for feature in features:
        if feature.available_at > prediction_time:
            raise ValueError(f"Leakage detected: {feature.name} became available after prediction time")


feature_store = FeatureStore()


def get_features(entity_id: str, as_of: datetime) -> list[Feature]:
    return feature_store.get_features(entity_id, as_of)
