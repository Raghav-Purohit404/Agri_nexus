"""farm_twin.mlops.datasets

Simple dataset registration with content‑hash versioning.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict

@dataclass(frozen=True)
class DatasetManifest:
    path: str
    version_id: str
    meta: Dict[str, Any]

def _hash_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(8192), b''):
            h.update(chunk)
    return h.hexdigest()

def register_dataset(path: str, meta: Dict[str, Any] | None = None) -> DatasetManifest:
    """Register a dataset file.

    Returns a :class:`DatasetManifest` whose ``version_id`` is the SHA‑256 hash of the
    file content. The manifest is immutable – calling again with the same path and
    unchanged content yields the same ``version_id``.
    """
    meta = meta or {}
    p = Path(path)
    if not p.is_file():
        raise FileNotFoundError(f"Dataset file not found: {path}")
    version = _hash_file(p)
    return DatasetManifest(path=str(p), version_id=version, meta=meta)
