"""Immutable experiment bundles with explicit environment and input hashes."""
from datetime import datetime, timezone
from hashlib import sha256
import importlib.metadata
import json
from pathlib import Path
import platform
import subprocess
import time
import tracemalloc
from typing import Any
from uuid import uuid4
from farm_twin.research.profiling import Profile


def file_hash(path: Path) -> str:
    return sha256(path.read_bytes()).hexdigest()


def git_identity() -> dict[str, str]:
    def git(*args: str) -> bytes:
        p = subprocess.run(["git", *args], capture_output=True, check=True)
        return p.stdout
    try:
        patch = git("diff", "HEAD", "--binary")
        tree = sha256(patch)
        for name in sorted(git("ls-files", "--others", "--exclude-standard", "-z").split(b"\0")):
            if name:
                tree.update(name + b"\0" + bytes.fromhex(file_hash(Path(name.decode("utf8")))))
        return {"commit": git("rev-parse", "HEAD").decode().strip(), "diff_hash": sha256(patch).hexdigest(),
                "working_tree_hash": tree.hexdigest()}
    except (subprocess.CalledProcessError, OSError, UnicodeError):
        return {"commit": "UNKNOWN", "diff_hash": "UNKNOWN", "working_tree_hash": "UNKNOWN"}


class RunBundle:
    def __init__(self, root: Path, study: str, config: dict[str, Any]):
        self.path = root / f"{study}-{uuid4().hex}"
        self.path.mkdir(parents=True, exist_ok=False)
        self.config = config
        self.started = time.perf_counter()
        self.profile = Profile()
        tracemalloc.start()
        self.study = study

    def finish(self, results: dict[str, Any], inputs: dict[str, str]) -> Path:
        _, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        result_file = self.path / "results.json"
        result_file.write_text(json.dumps(results, sort_keys=True, indent=2, allow_nan=False), encoding="utf8")
        versions = {}
        for package in ("numpy", "scipy", "pydantic", "aquacrop"):
            try:
                versions[package] = importlib.metadata.version(package)
            except importlib.metadata.PackageNotFoundError:
                versions[package] = "NOT INSTALLED"
        manifest = dict(study=self.study, config=self.config, inputs=inputs, git=git_identity(),
                        timestamp=datetime.now(timezone.utc).isoformat(), platform=platform.platform(),
                        processor=platform.processor(), python=platform.python_version(), dependencies=versions,
                        runtime_seconds=time.perf_counter()-self.started, peak_python_bytes=peak,
                        process_profile=self.profile.finish(),
                        results_sha256=file_hash(result_file), evidence="synthetic or explicitly imported")
        (self.path / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True), encoding="utf8")
        return self.path
