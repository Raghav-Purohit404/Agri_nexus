"""Final answer grounding and one-regeneration refusal policy."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable

from .evals import groundedness


@dataclass(frozen=True)
class GroundedAnswer:
    text: str
    refused: bool
    attempts: int
    evaluation: dict[str, Any]


def grounded_answer(generate: Callable[[int], str], evidence: list[dict[str, Any]]) -> GroundedAnswer:
    """Try once to regenerate unsupported numeric claims, then refuse them."""
    answer = ""
    report: dict[str, Any] = {}
    for attempt in range(2):
        answer = generate(attempt)
        report = groundedness(answer, evidence, tolerance=0.01)
        if report["passed"]:
            return GroundedAnswer(answer, False, attempt + 1, report)
    return GroundedAnswer(
        "I can’t state that number because it is not supported by the supplied evidence.",
        True,
        2,
        report,
    )
