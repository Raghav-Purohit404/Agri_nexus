"""Deterministic data-quality and model-validation gates."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict


class QualityGateResult(BaseModel):
    model_config = ConfigDict(frozen=True)
    proceed: bool
    missing: list[str]
    requests: list[str]
    assumptions_banner: str | None = None


def quality_gate(
    completeness: float,
    *,
    missing: list[str],
    voi_ranked: list[str] | None = None,
    threshold: float = 0.75,
    proceed_with_assumptions: bool = False,
) -> QualityGateResult:
    if not 0.0 <= completeness <= 1.0:
        raise ValueError("completeness must be between zero and one")
    if completeness >= threshold:
        return QualityGateResult(proceed=True, missing=[], requests=[])
    if proceed_with_assumptions:
        return QualityGateResult(
            proceed=True,
            missing=list(missing),
            requests=[],
            assumptions_banner="ASSUMPTIONS USED: data completeness is below the quality threshold.",
        )
    return QualityGateResult(proceed=False, missing=list(missing), requests=list(voi_ranked or []))


def validation_gate(flags: list[str], *, acknowledged: bool) -> bool:
    """Block placeholder crops until the user acknowledges their warning."""
    lowered = {flag.lower() for flag in flags}
    placeholder = bool(lowered & {"placeholder", "placeholder_crop", "placeholder_params"})
    if placeholder and not acknowledged:
        raise PermissionError("placeholder crop parameters require explicit acknowledgement")
    return True
