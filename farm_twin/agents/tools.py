"""farm_twin.agents.tools

Minimal tool specification and registry for the Agents MVP.
"""

from __future__ import annotations

from enum import Enum
from typing import Any, Callable, Dict, List

from pydantic import BaseModel, Field, ValidationError

class SideEffect(str, Enum):
    NONE = "NONE"
    READ_EXTERNAL = "READ_EXTERNAL"
    WRITE_STATE = "WRITE_STATE"
    WRITE_RECOMMENDATION = "WRITE_RECOMMENDATION"
    EXTERNAL_ACTION = "EXTERNAL_ACTION"

class ToolSpec(BaseModel):
    name: str
    input_model: Any  # placeholder for Pydantic model class
    output_model: Any
    side_effect: SideEffect = SideEffect.NONE
    approval_required: bool = False
    timeout_s: int = 30
    idempotent: bool = False
    allowed_agents: List[str] = Field(default_factory=list)

# Simple in‑memory registry
_tool_registry: Dict[str, ToolSpec] = {}

def register_tool(spec: ToolSpec) -> None:
    if spec.name in _tool_registry:
        raise ValueError(f"Tool '{spec.name}' already registered")
    _tool_registry[spec.name] = spec

def get_tool(name: str) -> ToolSpec:
    try:
        return _tool_registry[name]
    except KeyError as exc:
        raise ValueError(f"Tool '{name}' not found") from exc

def list_tools() -> List[ToolSpec]:
    return list(_tool_registry.values())

# Example registration (minimal set required by tests)
def _bootstrap():
    # quality.completeness dummy tool
    register_tool(
        ToolSpec(
            name="quality.completeness",
            input_model=dict,
            output_model=dict,
            side_effect=SideEffect.READ_EXTERNAL,
            approval_required=False,
            allowed_agents=["supervisor"],
        )
    )
    # fake tool for testing approval gate
    register_tool(
        ToolSpec(
            name="approval.request",
            input_model=dict,
            output_model=dict,
            side_effect=SideEffect.EXTERNAL_ACTION,
            approval_required=True,
            allowed_agents=["supervisor"],
        )
    )

_bootstrap()
