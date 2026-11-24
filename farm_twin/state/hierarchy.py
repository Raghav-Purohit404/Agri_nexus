"""farm_twin/state/hierarchy.py

Parameter resolution and dictionary merging across the 5-level spatial hierarchy:
GENERIC -> REGIONAL -> FARM -> PLOT -> ZONE.

Precedence rule:
Zone overrides Plot; Plot overrides Farm; Farm overrides Regional; Regional overrides Generic.
"""

from __future__ import annotations

from enum import Enum
from typing import Any, Mapping


class HierarchyLevel(str, Enum):
    """Hierarchy levels in order of increasing specificity."""
    GENERIC = "GENERIC"
    REGIONAL = "REGIONAL"
    FARM = "FARM"
    PLOT = "PLOT"
    ZONE = "ZONE"


def resolve_hierarchy_value(
    param_name: str,
    *,
    zone_val: Any = None,
    plot_val: Any = None,
    farm_val: Any = None,
    regional_val: Any = None,
    generic_val: Any = None,
) -> Any:
    """Resolves a single scalar or object parameter using the 5-tier precedence.

    Order of evaluation: zone -> plot -> farm -> regional -> generic.
    Returns the first value that is not None.

    Raises:
        KeyError: If all levels are None.
    """
    for val in (zone_val, plot_val, farm_val, regional_val, generic_val):
        if val is not None:
            return val
    raise KeyError(f"Parameter '{param_name}' could not be resolved at any hierarchy level")


def merge_hierarchy_dicts(
    generic: Mapping[str, Any] | None = None,
    regional: Mapping[str, Any] | None = None,
    farm: Mapping[str, Any] | None = None,
    plot: Mapping[str, Any] | None = None,
    zone: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Merges parameter dictionaries across the 5-tier hierarchy.

    Keys present in higher-specificity tiers overwrite keys from lower-specificity tiers.
    """
    merged: dict[str, Any] = {}
    for layer in (generic, regional, farm, plot, zone):
        if layer:
            merged.update(layer)
    return merged
