"""Strict, governed wrapper around tested application services."""

from __future__ import annotations

import hashlib
import inspect
import json
import time
from copy import deepcopy
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FutureTimeout
from dataclasses import dataclass
from enum import Enum
from typing import Any, Callable, Type

from pydantic import BaseModel, ConfigDict, RootModel, create_model

from farm_twin.core.errors import ApprovalRequiredError, FarmTwinError, MissingDataError


class SideEffect(str, Enum):
    NONE = "NONE"
    READ_EXTERNAL = "READ_EXTERNAL"
    WRITE_STATE = "WRITE_STATE"
    WRITE_RECOMMENDATION = "WRITE_RECOMMENDATION"
    EXTERNAL_ACTION = "EXTERNAL_ACTION"


@dataclass(frozen=True)
class ToolSpec:
    name: str
    input_model: Type[BaseModel]
    output_model: Type[BaseModel]
    handler: Callable[[BaseModel], Any]
    side_effect: SideEffect = SideEffect.NONE
    approval_required: bool = False
    requires_approval: bool | None = None
    timeout_s: float = 30.0
    idempotent: bool = False
    allowed_agents: frozenset[str] = frozenset()

    @property
    def needs_approval(self) -> bool:
        return self.approval_required if self.requires_approval is None else self.requires_approval


class EvidenceItem(BaseModel):
    model_config = ConfigDict(extra="forbid")
    tool_call_id: str
    summary: str
    numbers: dict[str, int | float]
    provenance: Any = None
    input_hash: str


class ToolRegistry:
    """Validate, authorize, execute, audit, and summarize service calls."""

    _FORBIDDEN_NAMES = {"calibration.promote", "data.overwrite_observation", "observation.update_measured"}

    def __init__(
        self,
        approval_validator: Callable[..., Any] | None = None,
        artifact_store: Callable[[dict[str, Any]], str] | None = None,
        max_inline_bytes: int = 32_000,
    ) -> None:
        self._tools: dict[str, ToolSpec] = {}
        self._calls: list[dict[str, Any]] = []
        self._evidence: list[EvidenceItem] = []
        self.approval_validator = approval_validator
        self.artifact_store = artifact_store
        self.max_inline_bytes = max_inline_bytes

    @property
    def calls(self) -> tuple[dict[str, Any], ...]:
        return tuple(dict(row) for row in self._calls)

    @property
    def evidence(self) -> tuple[EvidenceItem, ...]:
        return tuple(self._evidence)

    @property
    def names(self) -> tuple[str, ...]:
        return tuple(self._tools)

    def register(self, tool: ToolSpec) -> None:
        if tool.name in self._tools:
            raise ValueError(f"duplicate tool {tool.name}")
        if tool.timeout_s <= 0:
            raise ValueError("timeout_s must be positive")
        self._tools[tool.name] = tool

    def call(
        self,
        name: str,
        args: dict[str, Any],
        agent: str,
        approval_token: str | None = None,
        recommendation_id: str | None = None,
    ) -> dict[str, Any]:
        started = time.monotonic()
        call_id = hashlib.sha256(f"{name}:{started}".encode()).hexdigest()[:20]
        input_hash = hashlib.sha256(json.dumps(args, sort_keys=True, default=str).encode()).hexdigest()
        result: dict[str, Any]
        tool = self._tools.get(name)
        try:
            if tool is None:
                raise KeyError(f"unknown tool: {name}")
            # Required order: strict schema validation, then allow-list, then approval.
            unknown = set(args) - set(tool.input_model.model_fields)
            if unknown:
                raise ValueError(f"unknown input fields: {sorted(unknown)}")
            payload = tool.input_model.model_validate(args)
            if tool.allowed_agents and agent not in tool.allowed_agents:
                raise PermissionError("agent is not allowed to call this tool")
            if tool.side_effect == SideEffect.EXTERNAL_ACTION:
                raise PermissionError("agents cannot execute purchases, payments, or external actions")
            if name in self._FORBIDDEN_NAMES:
                raise PermissionError("this action is prohibited by governance policy")
            if tool.needs_approval and tool.side_effect in {
                SideEffect.WRITE_STATE, SideEffect.WRITE_RECOMMENDATION, SideEffect.EXTERNAL_ACTION
            }:
                if not approval_token or self.approval_validator is None:
                    raise ApprovalRequiredError("valid scoped approval token required")
                validator_args = (approval_token, recommendation_id, name, args)
                try:
                    parameter_count = len(inspect.signature(self.approval_validator).parameters)
                except (TypeError, ValueError):
                    parameter_count = 4
                accepted = (
                    self.approval_validator(*validator_args)
                    if parameter_count >= 4
                    else self.approval_validator(approval_token, name, args)
                )
                if not accepted:
                    raise ApprovalRequiredError("approval token rejected")
            raw = self._execute(tool, payload)
            parsed = tool.output_model.model_validate(raw)
            body = parsed.model_dump(mode="json")
            encoded = json.dumps(body, sort_keys=True, default=str).encode()
            artifact_ref = None
            if len(encoded) > self.max_inline_bytes:
                if self.artifact_store is None:
                    raise ValueError("large output requires artifact storage")
                artifact_ref = self.artifact_store(body)
                body = {"truncated": True, "serialized_bytes": len(encoded), "artifact_ref": artifact_ref}
            numbers = _numeric_values(raw)
            evidence = EvidenceItem(
                tool_call_id=call_id,
                summary=f"{name} returned {len(numbers)} numeric values",
                numbers=numbers,
                provenance=raw.get("provenance") if isinstance(raw, dict) else None,
                input_hash=input_hash,
            )
            self._evidence.append(evidence)
            result = {
                "ok": True, "result": body, "result_hash": hashlib.sha256(encoded).hexdigest(),
                "artifact_ref": artifact_ref, "evidence": evidence.model_dump(mode="json"),
            }
        except FarmTwinError as error:
            result = {"ok": False, "error": error.to_dict()}
        except Exception as error:
            code = "timeout" if isinstance(error, (TimeoutError, FutureTimeout)) else type(error).__name__.lower()
            result = {"ok": False, "error": {"code": code, "message": str(error), "context": {}}}
        finally:
            elapsed = time.monotonic() - started
            self._calls.append({
                "id": call_id,
                "name": name,
                "agent": agent,
                "args": deepcopy(args),
                "input_hash": input_hash,
                "duration_s": elapsed,
                "result_hash": result.get("result_hash"),
            })
        return result

    @staticmethod
    def _execute(tool: ToolSpec, payload: BaseModel) -> Any:
        attempts = 2 if tool.idempotent else 1
        for attempt in range(attempts):
            executor = ThreadPoolExecutor(max_workers=1)
            future = executor.submit(tool.handler, payload)
            try:
                value = future.result(timeout=tool.timeout_s)
                executor.shutdown(wait=False, cancel_futures=True)
                return value
            except (TimeoutError, ConnectionError, OSError):
                future.cancel()
                executor.shutdown(wait=False, cancel_futures=True)
                if attempt + 1 >= attempts:
                    raise
            except BaseException:
                executor.shutdown(wait=False, cancel_futures=True)
                raise
        raise RuntimeError("unreachable tool retry state")


def _numeric_values(value: Any, prefix: str = "") -> dict[str, int | float]:
    values: dict[str, int | float] = {}
    if isinstance(value, bool) or value is None:
        return values
    if isinstance(value, (int, float)):
        values[prefix or "value"] = value
    elif isinstance(value, dict):
        for key, child in value.items():
            values.update(_numeric_values(child, f"{prefix}.{key}" if prefix else str(key)))
    elif isinstance(value, (list, tuple)):
        for index, child in enumerate(value):
            values.update(_numeric_values(child, f"{prefix}[{index}]"))
    return values


def default_tool_registry(
    handlers: dict[str, Callable[[BaseModel], Any]] | None = None,
    *,
    approval_validator: Callable[..., Any] | None = None,
    artifact_store: Callable[[dict[str, Any]], str] | None = None,
    max_inline_bytes: int = 32_000,
) -> ToolRegistry:
    """Register the required service names; missing services fail as structured data."""
    names = (
        "quality.completeness", "crop.simulate_season", "optimize.allocate", "calibration.run",
        "calibration.status", "voi.rank_measurements", "report.build", "approval.request",
    )
    input_model = create_model("ToolArguments", __config__=ConfigDict(extra="forbid"))

    class ToolOutput(RootModel[dict[str, Any]]):
        pass

    registry = ToolRegistry(approval_validator, artifact_store, max_inline_bytes)
    for name in names:
        handler = (handlers or {}).get(name)
        def unavailable(_: BaseModel, tool_name: str = name) -> Any:
            raise MissingDataError("service handler is not configured", context={"tool": tool_name})
        effect = SideEffect.WRITE_RECOMMENDATION if name == "approval.request" else SideEffect.NONE
        registry.register(ToolSpec(
            name=name,
            input_model=input_model,
            output_model=ToolOutput,
            handler=handler or unavailable,
            side_effect=effect,
            requires_approval=False,
            idempotent=True,
            allowed_agents=frozenset({"supervisor", "quality", "agronomist", "planner", "calibration", "reporter"}),
        ))
    return registry
