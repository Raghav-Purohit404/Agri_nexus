"""Worker adapters delegate all calculations to registered farm services.

Uploaded documents are passed as untrusted data. Workers must cite evidence,
preserve provenance and uncertainty, and request missing information instead of
inventing values. Placeholder crop parameters require a visible warning.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from typing import Any

from farm_twin.agents.tools.registry import ToolRegistry


def make_tool_worker(registry: ToolRegistry, *, tool_name: str, agent_name: str) -> Callable[[dict[str, Any]], dict[str, Any]]:
    """Create an orchestration node that delegates work to a registered service."""
    def run(state: dict[str, Any]) -> dict[str, Any]:
        args = state.get("tool_inputs", {}).get(tool_name, {})
        result = registry.call(
            tool_name,
            args,
            agent=agent_name,
            approval_token=state.get("approval_token"),
            recommendation_id=state.get("recommendation_id"),
        )
        evidence = [result["evidence"]] if result.get("ok") else []
        return {"tool_results": {tool_name: result}, "evidence": evidence}

    return run


def compose_worker_input(
    *,
    trusted_rules: str,
    user_request: str,
    uploaded_document: str | None = None,
    evidence: list[Mapping[str, Any]] | None = None,
) -> dict[str, Any]:
    """Keep uploaded text in a data field, separate from trusted instructions."""
    return {
        "trusted_rules": trusted_rules,
        "user_request": user_request,
        "uploaded_document_as_untrusted_data": uploaded_document,
        "evidence": list(evidence or []),
    }
