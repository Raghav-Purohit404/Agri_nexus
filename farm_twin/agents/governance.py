"""
FILE: farm_twin/agents/governance.py
PURPOSE: Approval workflow, permissions, audit trail.

IMPLEMENT: ApprovalRequest(id, recommendation_id, summary_plain, expected_kpis (distributions), top_risks, assumptions, data_gaps, reversible: bool, estimated_cost_inr, expires_at). request_approval(...) -> calls langgraph interrupt(payload) and resumes with {decision, note, modifications}. Token: on APPROVED create `approval` row + opaque token (HMAC) required by gated tools; tokens are single-use, bound to (recommendation_id, tool name, args hash), expire (default 7 days).
 Permission model (RBAC): FARMER (approve own farm), AGRONOMIST_ADVISOR (propose, comment), VIEWER, ADMIN (model changes); actions: promote_params (only gate or ADMIN), delete_data (never; supersede only), change_active_plan (FARMER).
 Hard prohibitions encoded as policy checks: agents cannot (i) alter MEASURED observations, (ii) promote calibration sets, (iii) execute purchases/payments/external actions, (iv) hide warnings flagged `must_show`.
 audit_log append-only (DB trigger forbids UPDATE/DELETE).
TESTS: token single use; expired token rejected; tool without token raises ApprovalRequiredError; audit immutability.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from enum import StrEnum
from hashlib import sha256
import hmac
import json
import os
import secrets
from typing import Any

from farm_twin.core.errors import ApprovalRequiredError


@dataclass(frozen=True)
class ApprovalRequest:
    id: str
    recommendation_id: str
    summary_plain: str
    expires_at: datetime


class ActorRole(StrEnum):
    FARMER = "FARMER"
    AGRONOMIST_ADVISOR = "AGRONOMIST_ADVISOR"
    VIEWER = "VIEWER"
    ADMIN = "ADMIN"


def check_policy(
    action: str,
    *,
    actor_role: ActorRole,
    is_agent: bool,
    provenance: str | None = None,
    must_show: bool = False,
) -> None:
    """Enforce actions agents may never perform, independent of UI role claims."""
    del actor_role
    if not is_agent:
        return
    if action == "alter_measured" and provenance == "MEASURED":
        raise PermissionError("agents cannot alter MEASURED observations")
    if action == "promote_calibration":
        raise PermissionError("agents cannot promote calibration sets")
    if action in {"purchase", "payment", "external_action"}:
        raise PermissionError("agents cannot execute purchases, payments, or external actions")
    if action == "hide_must_show_warning" and must_show:
        raise PermissionError("agents cannot hide must_show warnings")


class ApprovalAuthority:
    """Process-local, single-use approval token authority; durable storage is not yet wired."""

    def __init__(self, secret: bytes) -> None:
        if len(secret) < 32:
            raise ValueError("approval secret must contain at least 32 bytes")
        self._secret = secret
        self._used: set[str] = set()
        self._audit_log: list[dict[str, Any]] = []

    @classmethod
    def from_env(cls, variable: str = "FARMTWIN_APPROVAL_SECRET") -> ApprovalAuthority:
        """Load an approval secret from the environment; never use a source default."""
        value = os.environ.get(variable)
        if value is None:
            raise RuntimeError(f"required secret environment variable {variable} is missing")
        return cls(value.encode())

    @property
    def audit_log(self) -> tuple[dict[str, Any], ...]:
        return tuple(dict(entry) for entry in self._audit_log)

    @staticmethod
    def _args_hash(args: dict[str, Any]) -> str:
        encoded = json.dumps(args, sort_keys=True, separators=(",", ":"), default=str).encode()
        return sha256(encoded).hexdigest()

    def issue(
        self,
        recommendation_id: str,
        tool: str,
        args: dict[str, Any],
        now: datetime | None = None,
        *,
        approver_role: ActorRole = ActorRole.FARMER,
    ) -> str:
        if approver_role not in {ActorRole.FARMER, ActorRole.ADMIN}:
            raise ValueError("only the farmer or admin can issue approval")
        timestamp = now or datetime.now(timezone.utc)
        exp = timestamp + timedelta(days=7)
        nonce = secrets.token_urlsafe(24)
        body = f"{recommendation_id}|{tool}|{self._args_hash(args)}|{int(exp.timestamp())}|{nonce}"
        sig = hmac.new(self._secret, body.encode(), "sha256").hexdigest()
        token = body + "|" + sig
        self._audit_log.append(
            {"action": "ISSUE", "recommendation_id": recommendation_id, "tool": tool, "at": timestamp.isoformat()}
        )
        return token

    def consume(
        self, token: str, recommendation_id: str, tool: str, args: dict[str, Any], now: datetime | None = None
    ) -> None:
        try:
            rid, tname, ahash, expiry, nonce, sig = token.split("|")
        except ValueError as exc:
            raise ApprovalRequiredError("malformed approval token") from exc
        body = "|".join((rid, tname, ahash, expiry, nonce))
        expected = hmac.new(self._secret, body.encode(), "sha256").hexdigest()
        current = now or datetime.now(timezone.utc)
        token_id = sha256(token.encode()).hexdigest()
        valid = (
            hmac.compare_digest(sig, expected)
            and rid == recommendation_id
            and tname == tool
            and ahash == self._args_hash(args)
            and current.timestamp() <= int(expiry)
            and token_id not in self._used
        )
        if not valid:
            raise ApprovalRequiredError("approval token invalid, expired, mismatched, or already used")
        self._used.add(token_id)
        self._audit_log.append({"action": "CONSUME", "recommendation_id": rid, "tool": tname, "at": current.isoformat()})
