"""Hash-pinned input manifests and safe execution dispatch for E1-E4.

A validated manifest establishes input integrity only. It does not establish scientific
validity or imply that an experiment ran; a registered experiment handler is required.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Callable

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ManifestInput(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    path: str
    sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    role: str = Field(min_length=1)
    synthetic: bool

    @field_validator("path")
    @classmethod
    def relative_path_only(cls, value: str) -> str:
        p = Path(value)
        if p.is_absolute() or ".." in p.parts or not value.strip():
            raise ValueError("input path must be a non-empty relative path")
        return value


class ExperimentManifest(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    schema_version: str = "1.0"
    experiment_id: str = Field(pattern=r"^E[1-4]_[A-Z_]+$")
    seed: int = Field(ge=0)
    simulator_version: str = Field(min_length=1)
    code_commit: str | None = None
    prior_sha256: str | None = Field(default=None, pattern=r"^[0-9a-f]{64}$")
    config: dict[str, Any] = Field(default_factory=dict)
    inputs: list[ManifestInput] = Field(min_length=1)


def load_manifest(path: Path) -> ExperimentManifest:
    """Load and validate a JSON experiment manifest."""
    return ExperimentManifest.model_validate_json(path.read_text(encoding="utf-8"))


def resolve_inputs(manifest: ExperimentManifest, input_root: Path) -> list[Path]:
    """Resolve all input paths below input_root and verify their recorded SHA-256."""
    root = input_root.resolve(strict=True)
    resolved: list[Path] = []
    for record in manifest.inputs:
        path = (root / record.path).resolve(strict=True)
        if not path.is_relative_to(root):
            raise ValueError(f"input path must remain inside {root}")
        if not path.is_file():
            raise ValueError(f"manifest input is not a file: {record.path}")
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if digest != record.sha256:
            raise ValueError(f"SHA-256 mismatch for {record.path}")
        resolved.append(path)
    return resolved


Handler = Callable[[ExperimentManifest, list[Path]], dict[str, Any]]
_HANDLERS: dict[str, Handler] = {}


def register_handler(experiment_id: str, handler: Handler) -> None:
    """Register an explicitly implemented experiment execution function."""
    if not experiment_id.startswith(("E1_", "E2_", "E3_", "E4_")):
        raise ValueError("only E1-E4 experiment handlers may be registered")
    _HANDLERS[experiment_id] = handler


def prepare_experiment(
    experiment_id: str,
    manifest_path: Path,
    *,
    input_root: Path,
) -> dict[str, Any]:
    """Validate then dispatch; absent manifests/handlers remain explicitly NOT RUN."""
    if not manifest_path.is_file():
        return {"experiment_id": experiment_id, "status": "NOT RUN", "measured": "NOT MEASURED", "reason": f"manifest absent: {manifest_path}"}
    manifest = load_manifest(manifest_path)
    if manifest.experiment_id != experiment_id:
        raise ValueError(f"manifest experiment_id {manifest.experiment_id} does not match {experiment_id}")
    files = resolve_inputs(manifest, input_root)
    handler = _HANDLERS.get(experiment_id)
    if handler is None:
        return {"experiment_id": experiment_id, "status": "NOT RUN", "measured": "NOT MEASURED", "manifest_sha256": hashlib.sha256(manifest_path.read_bytes()).hexdigest(), "reason": "validated inputs are present but no verified execution handler is registered"}
    result = handler(manifest, files)
    return {**result, "manifest_sha256": hashlib.sha256(manifest_path.read_bytes()).hexdigest()}


def save_manifest(manifest: ExperimentManifest, path: Path) -> None:
    """Write deterministic JSON for reproducible, reviewable manifests."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(manifest.model_dump(mode="json"), sort_keys=True, indent=2) + "\n", encoding="utf-8")
