"""Immutable, content-addressed dataset manifests."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Mapping


@dataclass(frozen=True)
class DatasetManifest:
    path: str
    version_id: str
    content_sha256: str
    meta: Mapping[str, Any]
    manifest_path: str


def _hash_file(path: Path) -> str:
    hasher = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def register_dataset(
    path: str | Path,
    meta: Mapping[str, Any] | None = None,
    *,
    manifest_dir: str | Path | None = None,
) -> DatasetManifest:
    """Hash dataset bytes and write an immutable JSON manifest for that version."""
    dataset = Path(path).resolve()
    if not dataset.is_file():
        raise FileNotFoundError(f"Dataset file not found: {dataset}")
    content_hash = _hash_file(dataset)
    metadata = dict(meta or {})
    directory = Path(manifest_dir).resolve() if manifest_dir else dataset.parent / ".farm_twin_manifests"
    directory.mkdir(parents=True, exist_ok=True)
    manifest_path = directory / f"{content_hash}.json"
    manifest = {
        "path": str(dataset),
        "version_id": content_hash,
        "content_sha256": content_hash,
        "meta": metadata,
    }
    serialized = json.dumps(manifest, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n"
    try:
        with manifest_path.open("x", encoding="utf-8", newline="\n") as handle:
            handle.write(serialized)
    except FileExistsError:
        existing = json.loads(manifest_path.read_text(encoding="utf-8"))
        if existing != manifest:
            raise ValueError("dataset manifest is immutable and already exists with different metadata")
    return DatasetManifest(str(dataset), content_hash, content_hash, dict(metadata), str(manifest_path))
