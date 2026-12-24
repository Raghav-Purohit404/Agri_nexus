"""Typed request for a bounded research-only background run."""
from typing import Literal

from pydantic import BaseModel, ConfigDict, model_validator
from pydantic import Field

from farm_twin.research.contracts import EventRevision, MAX_RESEARCH_SEED


class ResearchRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    study: Literal["FT01", "FT02", "FT03", "FT04"]
    mode: Literal["smoke", "development", "benchmark"] = "smoke"
    seed: int = Field(default=20261214, ge=0, le=MAX_RESEARCH_SEED)
    repetitions: int = Field(default=1, ge=1, le=20)


class DatasetImport(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str = Field(min_length=1, max_length=120)
    events: list[EventRevision] = Field(min_length=1, max_length=1000)


class SnapshotRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    dataset_id: str
    farm_id: str
    consent_scope: str
    as_of: str
    split_id: str
    transform_hash: str


class ExecutionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    dataset_id: str
    seed: int = Field(ge=0, le=MAX_RESEARCH_SEED)
    total: int = Field(ge=1, le=10000)
    study: Literal["synthetic_heat", "FT01", "FT02", "FT03", "FT04"] = "synthetic_heat"
    mode: Literal["smoke", "development", "benchmark"] = "smoke"

    @model_validator(mode="after")
    def bounded_study(self) -> "ExecutionRequest":
        if self.study != "synthetic_heat" and self.total > 20:
            raise ValueError("study repetitions cannot exceed 20")
        return self


def research_job(payload: dict[str, object]) -> dict[str, object]:
    from pathlib import Path
    from uuid import uuid4

    from farm_twin.research.study_batch import BatchConfig, run_batch

    request = ResearchRequest.model_validate(payload)
    config = BatchConfig.model_validate(request.model_dump())
    directory = Path("artifacts/research/batches") / uuid4().hex
    units = run_batch(config, directory)
    return {"status": "research_only", "study": request.study,
            "directory": str(directory), "units": units}
