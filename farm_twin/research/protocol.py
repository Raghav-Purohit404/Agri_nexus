"""Frozen evaluation protocol and independent-block reporting."""
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from farm_twin.research.contracts import digest
from farm_twin.research.evaluation import paired_interval


class Protocol(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")
    endpoint: str = Field(min_length=1)
    comparator: str = Field(min_length=1)
    margin: float = Field(gt=0, allow_inf_nan=False)
    guardrails: tuple[str, ...]
    split: str = Field(min_length=1)
    seeds: tuple[int, ...]
    budget: int = Field(gt=0)
    failure_definition: str = Field(min_length=1)
    inclusion: tuple[str, ...] = ()
    exclusion: tuple[str, ...] = ()
    method: Literal["paired_block_bootstrap"] = "paired_block_bootstrap"

    @property
    def fingerprint(self) -> str:
        return digest(self.model_dump(mode="json"))


def evaluate_protocol(protocol: Protocol, gains: list[float], blocks: list[str]) -> dict[str, object]:
    if len(gains) != len(blocks):
        raise ValueError("paired gains and blocks required")
    if len(set(blocks)) < 2:
        return dict(status="INSUFFICIENT_EVIDENCE", protocol=protocol.fingerprint)
    interval = paired_interval(gains, blocks, seed=protocol.seeds[0] if protocol.seeds else 0)
    return dict(status="SYNTHETIC_BENCHMARK", protocol=protocol.fingerprint, interval=vars(interval),
                practical_threshold=protocol.margin, threshold_exceeded=interval.low > protocol.margin)
