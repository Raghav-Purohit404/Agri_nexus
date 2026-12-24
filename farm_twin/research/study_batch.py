"""Resumable study repetitions using the same kernels as the CLI.

Each unit is a complete experiment, preserving joint optimization constraints.
Checkpoint files contain verified results, never private source records.
"""
from hashlib import sha256
import json
from math import isfinite
from pathlib import Path
from tempfile import NamedTemporaryFile
from time import monotonic
from typing import Literal, NotRequired, TypedDict, cast

from pydantic import BaseModel, ConfigDict, Field

from farm_twin.research.contracts import MAX_RESEARCH_SEED, digest


class BatchConfig(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")
    study: Literal["FT01", "FT02", "FT03", "FT04"]
    mode: Literal["smoke", "development", "benchmark"] = "smoke"
    seed: int = Field(default=20261214, ge=0, le=MAX_RESEARCH_SEED)
    repetitions: int = Field(default=1, ge=1, le=20)
    version: Literal["batch-v1"] = "batch-v1"


class BatchUnit(TypedDict):
    seed: int
    results_sha256: str
    manifest_sha256: NotRequired[str]
    bundle: str


def save_checkpoint(path: Path, config: BatchConfig, units: list[BatchUnit]) -> None:
    body = {"config": config.model_dump(mode="json"), "units": units}
    body["digest"] = digest(body)
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(mode="w", encoding="utf8", dir=path.parent, delete=False) as f:
        temporary = Path(f.name)
        json.dump(body, f, sort_keys=True, allow_nan=False)
    temporary.replace(path)


def load_checkpoint(path: Path, config: BatchConfig) -> list[BatchUnit]:
    if not path.exists():
        return []
    body = json.loads(path.read_text(encoding="utf8"))
    signature = body.pop("digest", None)
    if signature != digest(body) or body["config"] != config.model_dump(mode="json"):
        raise ValueError("checkpoint integrity or configuration mismatch")
    units = cast(list[BatchUnit], body["units"])
    if len(units) > config.repetitions or any(
        unit["seed"] != config.seed+i for i, unit in enumerate(units)
    ):
        raise ValueError("invalid checkpoint sequence")
    for unit in units:
        bundle = (path.parent / unit["bundle"]).resolve()
        if not bundle.is_relative_to(path.parent.resolve()):
            raise ValueError("invalid checkpoint bundle")
        if sha256((bundle / "results.json").read_bytes()).hexdigest() != unit["results_sha256"]:
            raise ValueError("checkpoint result integrity mismatch")
        manifest = bundle / "manifest.json"
        if not manifest.is_file():
            raise ValueError("checkpoint manifest integrity mismatch")
        expected_manifest = unit.get("manifest_sha256")
        if expected_manifest is not None:
            if sha256(manifest.read_bytes()).hexdigest() != expected_manifest:
                raise ValueError("checkpoint manifest integrity mismatch")
        else:
            # Older checkpoints did not hash the manifest itself.
            try:
                legacy = json.loads(manifest.read_text(encoding="utf8"))
                if legacy.get("results_sha256") != unit["results_sha256"]:
                    raise ValueError("checkpoint manifest integrity mismatch")
            except (json.JSONDecodeError, AttributeError) as exc:
                raise ValueError("checkpoint manifest integrity mismatch") from exc
    return units


def main() -> None:
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--directory", type=Path, required=True)
    parser.add_argument("--max-units", type=int)
    parser.add_argument("--max-seconds", type=float,
                        help="Stop before starting another unit after this time budget")
    args = parser.parse_args()
    config = BatchConfig.model_validate_json(args.config.read_text(encoding="utf8"))
    print(json.dumps(run_batch(config, args.directory, max_units=args.max_units,
                               max_seconds=args.max_seconds), indent=2))


def run_batch(config: BatchConfig, directory: Path, *, max_units: int | None = None,
              max_seconds: float | None = None) -> list[BatchUnit]:
    from farm_twin.research.experiments.run import run_study

    if max_units is not None and max_units < 0:
        raise ValueError("max_units must be nonnegative")
    if max_seconds is not None and (not isfinite(max_seconds) or max_seconds < 0):
        raise ValueError("max_seconds must be finite and nonnegative")
    deadline = None if max_seconds is None else monotonic() + max_seconds
    checkpoint = directory / "checkpoint.json"
    units = load_checkpoint(checkpoint, config)
    stop = config.repetitions if max_units is None else min(config.repetitions, len(units)+max_units)
    for i in range(len(units), stop):
        if deadline is not None and monotonic() >= deadline:
            break
        bundle = run_study(config.study, config.mode, config.seed+i, directory / "bundles")
        raw = (bundle / "results.json").read_bytes()
        manifest = (bundle / "manifest.json").read_bytes()
        units.append({"seed": config.seed+i, "results_sha256": sha256(raw).hexdigest(),
                      "manifest_sha256": sha256(manifest).hexdigest(),
                      "bundle": str(bundle.relative_to(directory))})
        save_checkpoint(checkpoint, config, units)
    return units


if __name__ == "__main__":
    main()
