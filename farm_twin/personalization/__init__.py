"""farm_twin.personalization

Farmer personalization layer: profiles, CRRA risk preferences, resource constraints,
and local knowledge entries.
"""

from __future__ import annotations

from farm_twin.personalization.profile import FarmerProfile, PreferenceProfile
from farm_twin.personalization.constraints import ConstraintSet
from farm_twin.personalization.knowledge import LocalKnowledgeEntry

__all__ = [
    "FarmerProfile",
    "PreferenceProfile",
    "ConstraintSet",
    "LocalKnowledgeEntry",
]
