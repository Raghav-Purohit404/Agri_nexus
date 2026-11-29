"""Model lifecycle governed only by calibration PromotionDecision objects."""

from __future__ import annotations

from enum import Enum

from farm_twin.calibration.promotion_gate import PromotionDecision


class ModelState(str, Enum):
    CANDIDATE = "candidate"
    VALIDATED = "validated"
    ACTIVE = "active"
    RETIRED = "retired"
    REJECTED = "rejected"


class ModelRegistry:
    def __init__(self) -> None:
        self._models: dict[str, ModelState] = {}
        self._decisions: dict[str, PromotionDecision] = {}

    def register(self, model_id: str) -> None:
        if model_id in self._models:
            raise ValueError(f"Model {model_id} already registered")
        self._models[model_id] = ModelState.CANDIDATE

    def promote(self, model_id: str, decision: PromotionDecision) -> None:
        self._ensure_exists(model_id)
        if not isinstance(decision, PromotionDecision):
            raise TypeError("promotion requires a PromotionDecision from the calibration gate")
        if not decision.promote:
            self._models[model_id] = ModelState.REJECTED
            self._decisions[model_id] = decision
            raise ValueError("promotion gate rejected the candidate: " + "; ".join(decision.reasons))
        current = self._models[model_id]
        if current == ModelState.CANDIDATE:
            self._models[model_id] = ModelState.VALIDATED
        elif current == ModelState.VALIDATED:
            self._models[model_id] = ModelState.ACTIVE
        else:
            raise ValueError(f"Cannot promote model from state {current}")
        self._decisions[model_id] = decision

    def retire(self, model_id: str) -> None:
        self._ensure_exists(model_id)
        if self._models[model_id] != ModelState.ACTIVE:
            raise ValueError("only active models can be retired")
        self._models[model_id] = ModelState.RETIRED

    def reject(self, model_id: str) -> None:
        self._ensure_exists(model_id)
        self._models[model_id] = ModelState.REJECTED

    def state(self, model_id: str) -> ModelState:
        self._ensure_exists(model_id)
        return self._models[model_id]

    def updated_because(self, model_id: str) -> str:
        self._ensure_exists(model_id)
        decision = self._decisions.get(model_id)
        if decision is None:
            return f"Model {model_id} remains a candidate; no promotion gate decision exists."
        if decision.promote:
            return f"Model {model_id} changed because the calibration promotion gate passed."
        return f"Model {model_id} was rejected because the promotion gate found: {'; '.join(decision.reasons)}."

    def _ensure_exists(self, model_id: str) -> None:
        if model_id not in self._models:
            raise KeyError(f"Model {model_id} not known")
