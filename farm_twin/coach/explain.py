"""Evidence-grounded explanations for coach recommendations."""

from __future__ import annotations

import json
from collections.abc import Mapping
from typing import Any, Literal


def explain(level: Literal["short", "medium", "full"], evidence: Mapping[str, Any]) -> str:
    """Format only supplied evidence; missing evidence is stated plainly."""
    if not evidence:
        return "There is not enough supplied evidence to explain this recommendation."
    rendered = [f"{key}: {json.dumps(value, ensure_ascii=False, sort_keys=True)}" for key, value in evidence.items()]
    if level == "short":
        return "Recommendation based on the supplied evidence: " + "; ".join(rendered) + "."
    if level == "medium":
        return "The recommendation uses these supplied observations and model outputs. " + " ".join(rendered)
    if level == "full":
        return "Evidence and assumptions supplied for this recommendation:\n" + "\n".join(rendered)
    raise ValueError(f"unsupported explanation level: {level}")
