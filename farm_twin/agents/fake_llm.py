"""Deterministic scripted model stub for agent workflow evaluations."""

from __future__ import annotations

from collections import deque
from typing import Any


class FakeLLM:
    def __init__(self, scripted: list[Any]) -> None:
        self._scripted = deque(scripted)
        self.calls: list[Any] = []

    def invoke(self, prompt: Any) -> Any:
        self.calls.append(prompt)
        if not self._scripted:
            raise RuntimeError("FakeLLM script exhausted")
        response = self._scripted.popleft()
        return response(prompt) if callable(response) else response
