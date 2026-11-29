"""farm_twin.mlops.registry

Simple model registry with state transitions and promotion‑gate checks.
"""

from __future__ import annotations

from enum import Enum
from typing import Dict

class ModelState(str, Enum):
    CANDIDATE = "candidate"
    VALIDATED = "validated"
    ACTIVE = "active"
    RETIRED = "retired"
    REJECTED = "rejected"

class ModelRegistry:
    def __init__(self) -> None:
        self._models: Dict[str, ModelState] = {}

    def register(self, model_id: str) -> None:
        if model_id in self._models:
            raise ValueError(f"Model {model_id} already registered")
        self._models[model_id] = ModelState.CANDIDATE

    def promote(self, model_id: str, gate_passed: bool) -> None:
        """Promote a model to the next state.

        *gate_passed* must be True for transition to VALIDATED or ACTIVE.
        """
        if model_id not in self._models:
            raise KeyError(f"Model {model_id} not known")
        cur = self._models[model_id]
        if cur == ModelState.CANDIDATE:
            if not gate_passed:
                raise ValueError("Promotion gate not passed for candidate")
            self._models[model_id] = ModelState.VALIDATED
        elif cur == ModelState.VALIDATED:
            if not gate_passed:
                raise ValueError("Promotion gate not passed for validated model")
            self._models[model_id] = ModelState.ACTIVE
        else:
            raise ValueError(f"Cannot promote model from state {cur}")

    def retire(self, model_id: str) -> None:
        self._ensure_exists(model_id)
        self._models[model_id] = ModelState.RETIRED

    def reject(self, model_id: str) -> None:
        self._ensure_exists(model_id)
        self._models[model_id] = ModelState.REJECTED

    def state(self, model_id: str) -> ModelState:
        self._ensure_exists(model_id)
        return self._models[model_id]

    def _ensure_exists(self, model_id: str) -> None:
        if model_id not in self._models:
            raise KeyError(f"Model {model_id} not known")
