"""Resumable, hash-chained runner for externally supplied parameter draws.

This orchestration seam does not define priors, likelihoods, or calibration and
contains no HALO logic. Callers supply parameter draws and a deterministic
simulator adapter; the job records every input/output and range membership.
"""

from __future__ import annotations
from numpy.typing import NDArray

from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import tempfile
import time
from typing import Any, Callable

import numpy as np


@dataclass(frozen=True)
class PriorRangeJobResult:
    completed_runs: int
    total_runs: int
    in_range_count: int
    in_range_coverage: float
    log_sha256: str
    elapsed_seconds_this_call: float
    measured_seconds_per_run_this_call: float | None
    manifest_sha256: str
    complete: bool


def _canonical_hash(value: Any) -> str:
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def _atomic_json(path: Path, value: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=path.parent, delete=False) as handle:
        json.dump(value, handle, sort_keys=True, separators=(",", ":"), allow_nan=False)
        handle.write("\n")
        temporary = Path(handle.name)
    temporary.replace(path)


def run_prior_range_job(
    *,
    draws: NDArray[Any],
    prior_bounds: NDArray[Any],
    simulator: Callable[[NDArray[Any]], Any],
    output_dir: str | Path,
    simulator_version: str,
    simulator_hash: str,
    prior_hash: str,
    code_commit: str,
    seed: int,
    chunk_size: int = 256,
    in_range_bounds: NDArray[Any] | None = None,
    max_new_runs: int | None = None,
) -> PriorRangeJobResult:
    """Run supplied draws in durable chunks, verifying log/checkpoint on resume.

    Draws outside `prior_bounds` are rejected. `in_range_bounds` may describe a
    trained model's supported domain and is measured separately from the prior.
    """
    samples = np.asarray(draws, dtype=float)
    prior = np.asarray(prior_bounds, dtype=float)
    model_range = prior if in_range_bounds is None else np.asarray(in_range_bounds, dtype=float)
    if samples.ndim != 2 or samples.shape[0] == 0 or samples.shape[1] == 0:
        raise ValueError("draws must be a non-empty [run, parameter] matrix")
    if prior.shape != (samples.shape[1], 2) or model_range.shape != prior.shape:
        raise ValueError("prior and in-range bounds must have shape [parameter, (lower, upper)]")
    if not np.isfinite(samples).all() or not np.isfinite(prior).all() or not np.isfinite(model_range).all():
        raise ValueError("draws and bounds must be finite")
    if np.any(prior[:, 1] <= prior[:, 0]) or np.any(model_range[:, 1] <= model_range[:, 0]):
        raise ValueError("each bound must have upper > lower")
    if chunk_size < 1 or (max_new_runs is not None and max_new_runs < 1):
        raise ValueError("chunk_size and max_new_runs must be positive")
    prior_inside = np.all((samples >= prior[:, 0]) & (samples <= prior[:, 1]), axis=1)
    if not prior_inside.all():
        raise ValueError("draws contain values outside prior bounds")

    directory = Path(output_dir)
    directory.mkdir(parents=True, exist_ok=True)
    log_path = directory / "results.jsonl"
    checkpoint_path = directory / "checkpoint.json"
    manifest = {
        "schema_version": 1,
        "input_data_sha256": _canonical_hash(samples.tolist()),
        "prior_bounds": prior.tolist(),
        "in_range_bounds": model_range.tolist(),
        "prior_hash": prior_hash,
        "simulator_version": simulator_version,
        "simulator_hash": simulator_hash,
        "code_commit": code_commit,
        "seed": int(seed),
        "total_runs": int(len(samples)),
    }
    manifest_hash = _canonical_hash(manifest)
    manifest_path = directory / "manifest.json"
    if manifest_path.exists():
        existing = json.loads(manifest_path.read_text(encoding="utf-8"))
        if existing != {**manifest, "manifest_sha256": manifest_hash}:
            raise ValueError("resume manifest differs from requested inputs, prior, simulator or code")
    else:
        if log_path.exists() or checkpoint_path.exists():
            raise ValueError("job log/checkpoint exists without a matching manifest")
        _atomic_json(manifest_path, {**manifest, "manifest_sha256": manifest_hash})

    previous_hash = manifest_hash
    records: list[dict[str, Any]] = []
    if log_path.exists():
        with log_path.open("r", encoding="utf-8") as handle:
            for expected_index, line in enumerate(handle):
                try:
                    record = json.loads(line)
                except json.JSONDecodeError as exc:
                    raise ValueError("result log contains an incomplete or invalid JSON line") from exc
                record_hash = record.pop("record_sha256", None)
                if record.get("index") != expected_index or record.get("previous_sha256") != previous_hash:
                    raise ValueError("result log sequence or hash chain is invalid")
                if record.get("draw") != samples[expected_index].tolist():
                    raise ValueError("result log draw does not match the manifest input matrix")
                if record_hash != _canonical_hash(record):
                    raise ValueError("result log record hash does not match contents")
                record["record_sha256"] = record_hash
                records.append(record)
                previous_hash = record_hash
    if len(records) > len(samples):
        raise ValueError("result log contains more rows than requested draws")
    if checkpoint_path.exists():
        checkpoint = json.loads(checkpoint_path.read_text(encoding="utf-8"))
        checkpoint_index = checkpoint.get("next_index", -1)
        checkpoint_hash = manifest_hash if checkpoint_index == 0 else (
            records[checkpoint_index - 1]["record_sha256"] if 0 < checkpoint_index <= len(records) else None
        )
        if (
            checkpoint.get("manifest_sha256") != manifest_hash
            or checkpoint_index < 0
            or checkpoint_index > len(records)
            or checkpoint.get("last_record_sha256") != checkpoint_hash
        ):
            raise ValueError("checkpoint does not match the verified result log")
    if not checkpoint_path.exists() or checkpoint.get("next_index") != len(records):
        _atomic_json(
            checkpoint_path,
            {"next_index": len(records), "last_record_sha256": previous_hash, "manifest_sha256": manifest_hash},
        )

    initial_count = len(records)
    remaining_new = len(samples) - initial_count
    limit = remaining_new if max_new_runs is None else min(remaining_new, max_new_runs)
    stop_at = initial_count + limit
    started = time.perf_counter()
    with log_path.open("a", encoding="utf-8", newline="\n") as handle:
        while len(records) < stop_at:
            chunk_end = min(stop_at, len(records) + chunk_size)
            for index in range(len(records), chunk_end):
                draw = samples[index].copy()
                output = simulator(draw)
                # Round-trip through JSON now so an unserializable result cannot corrupt the job log.
                serialized_output = json.loads(json.dumps(output, sort_keys=True, allow_nan=False))
                in_range = bool(np.all((draw >= model_range[:, 0]) & (draw <= model_range[:, 1])))
                record = {
                    "index": index,
                    "draw": draw.tolist(),
                    "output": serialized_output,
                    "in_range": in_range,
                    "previous_sha256": previous_hash,
                }
                record_hash = _canonical_hash(record)
                stored = {**record, "record_sha256": record_hash}
                handle.write(json.dumps(stored, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n")
                records.append(stored)
                previous_hash = record_hash
            handle.flush()
            import os

            os.fsync(handle.fileno())
            _atomic_json(
                checkpoint_path,
                {"next_index": len(records), "last_record_sha256": previous_hash, "manifest_sha256": manifest_hash},
            )
    elapsed = time.perf_counter() - started
    in_range_count = sum(bool(record["in_range"]) for record in records)
    return PriorRangeJobResult(
        completed_runs=len(records),
        total_runs=len(samples),
        in_range_count=in_range_count,
        in_range_coverage=in_range_count / len(records) if records else 0.0,
        log_sha256=previous_hash,
        elapsed_seconds_this_call=elapsed,
        measured_seconds_per_run_this_call=elapsed / limit if limit else None,
        manifest_sha256=manifest_hash,
        complete=len(records) == len(samples),
    )
