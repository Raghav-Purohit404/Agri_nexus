"""Deterministic, atomic local checkpoints for independent computational chunks."""
from collections.abc import Callable
import json
from pathlib import Path
from typing import Any

import numpy as np

from farm_twin.research.contracts import digest


class FileCheckpoint:
    def __init__(self, path: Path, protocol: str, seed: int):
        self.path, self.protocol, self.seed = path, protocol, seed
        self.values: list[Any] = []
        if path.exists():
            body = json.loads(path.read_text(encoding="utf8"))
            payload = body["payload"]
            if body["digest"] != digest(payload) or payload["protocol"] != protocol or payload["seed"] != seed:
                raise ValueError("checkpoint identity or digest mismatch")
            self.values = payload["values"]

    @property
    def count(self) -> int:
        return len(self.values)

    def append(self, value: Any) -> None:
        values = [*self.values, value]
        payload = dict(protocol=self.protocol, seed=self.seed, values=values)
        body = json.dumps(dict(payload=payload, digest=digest(payload)), allow_nan=False)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary = self.path.with_suffix(self.path.suffix + ".tmp")
        temporary.write_text(body, encoding="utf8")
        temporary.replace(self.path)
        self.values = values


def execute_chunks(checkpoint: FileCheckpoint, *, total: int,
                   compute: Callable[[int, np.random.Generator], Any],
                   stop: Callable[[], bool] = lambda: False) -> list[Any]:
    if total < checkpoint.count or total < 0:
        raise ValueError("checkpoint exceeds requested work")
    for i in range(checkpoint.count, total):
        if stop():
            break
        rng = np.random.default_rng(np.random.SeedSequence([checkpoint.seed, i]))
        checkpoint.append(compute(i, rng))
    return checkpoint.values.copy()
