"""farm_twin/personalization/knowledge.py

Structured storage for local indigenous agronomic knowledge, farmer observations,
and vernacular farm wisdom.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

TopicType = Literal["variety", "sowing_practice", "observed_pest", "soil_amendment"]
SourceType = Literal["farmer_reported", "community", "extension_worker"]


@dataclass(frozen=True)
class LocalKnowledgeEntry:
    """A verified or reported local knowledge observation.

    Attributes:
        entry_id: Unique record ID.
        topic: Agronomic category ('variety', 'sowing_practice', 'observed_pest', 'soil_amendment').
        content: Natural language or structured description of the practice or observation.
        source: Provenance source of the wisdom ('farmer_reported', 'community', 'extension_worker').
        confidence: Confidence score in [0.0, 1.0].
        date_recorded: ISO-8601 date string when recorded.
    """

    entry_id: str
    topic: TopicType
    content: str
    source: SourceType
    confidence: float = 0.5
    date_recorded: str = "2026-01-01"

    def __post_init__(self) -> None:
        valid_topics = ("variety", "sowing_practice", "observed_pest", "soil_amendment")
        if self.topic not in valid_topics:
            raise ValueError(f"Invalid topic: {self.topic}. Must be one of {valid_topics}")
        valid_sources = ("farmer_reported", "community", "extension_worker")
        if self.source not in valid_sources:
            raise ValueError(f"Invalid source: {self.source}. Must be one of {valid_sources}")
        if not (0.0 <= self.confidence <= 1.0):
            raise ValueError(f"confidence must be in [0.0, 1.0], got {self.confidence}")
