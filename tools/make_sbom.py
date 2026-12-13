"""Generate a CycloneDX JSON inventory from installed Python distributions."""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from importlib import metadata
from pathlib import Path
from typing import Any
from urllib.parse import quote
from uuid import NAMESPACE_URL, uuid5
from hashlib import sha256
import os


def build_sbom(distributions: list[dict[str, str]] | None = None) -> dict[str, Any]:
    packages = distributions
    if packages is None:
        packages = [{
            "name": dist.metadata["Name"],
            "version": dist.version,
            "license": dist.metadata.get("License-Expression") or dist.metadata.get("License") or "NOASSERTION",
        } for dist in metadata.distributions() if dist.metadata.get("Name")]
    components = []
    for package in sorted(packages, key=lambda item: item["name"].lower()):
        name, version = package.get("name"), package.get("version")
        if not name or not version:
            raise ValueError("each SBOM component requires a known package name and version")
        license_name = package.get("license") or "NOASSERTION"
        if license_name.strip().upper() in {"UNKNOWN", "NONE", "UNSPECIFIED"}:
            license_name = "NOASSERTION"
        components.append({
            "type": "library",
            "name": name,
            "version": version,
            "purl": f"pkg:pypi/{quote(name.lower().replace('_', '-'), safe='-')}@{quote(version, safe='.-+')}",
            "licenses": [{"license": {"name": license_name}}],
        })
    canonical = json.dumps(components, sort_keys=True, separators=(",", ":"))
    digest = sha256(canonical.encode("utf-8")).hexdigest()
    source_epoch = os.environ.get("SOURCE_DATE_EPOCH")
    timestamp = datetime.fromtimestamp(int(source_epoch), timezone.utc) if source_epoch else datetime.now(timezone.utc)
    return {
        "bomFormat": "CycloneDX",
        "specVersion": "1.5",
        "serialNumber": f"urn:uuid:{uuid5(NAMESPACE_URL, digest)}",
        "version": 1,
        "metadata": {"timestamp": timestamp.isoformat(), "tools": [{"name": "farm-twin-make-sbom"}], "properties": [{"name": "componentSha256", "value": digest}]},
        "components": components,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="sbom.cdx.json")
    args = parser.parse_args()
    destination = Path(args.output)
    destination.write_text(json.dumps(build_sbom(), indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"Wrote {len(json.loads(destination.read_text(encoding='utf-8'))['components'])} components to {destination}")


if __name__ == "__main__":
    main()
