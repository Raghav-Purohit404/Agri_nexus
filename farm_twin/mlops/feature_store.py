"""farm_twin.mlops.feature_store

Simple in‑memory feature store with timestamps and leakage checking.
"""

from __future__ import annotations

import datetime
from dataclasses import dataclass
from typing import Dict, List, Any

@dataclass(frozen=True)
class Feature:
    entity_id: str
    name: str
    value: Any
    available_at: datetime.datetime

class FeatureStore:
    def __init__(self) -> None:
        self._features: List[Feature] = []

    def add(self, feature: Feature) -> None:
        self._features.append(feature)

    def get_features(self, entity_id: str, as_of: datetime.datetime) -> List[Feature]:
        return [f for f in self._features if f.entity_id == entity_id and f.available_at <= as_of]

    def leakage_test(self, features: List[Feature], prediction_time: datetime.datetime) -> None:
        for f in features:
            if f.available_at > prediction_time:
                raise ValueError("Leakage detected: feature available after prediction time")

# Global singleton for convenience
feature_store = FeatureStore()
