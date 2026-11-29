"""Generate a CycloneDX JSON inventory from installed Python distributions."""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from importlib import metadata
from pathlib import Path
from typing import Any
from urllib.parse import quote
from uuid import uuid4


def build_sbom(distributions: list[dict[str, str]] | None = None) -> dict[str, Any]:
    packages = distributions
    if packages is None:
        packages = [{"name": dist.metadata["Name"], "version": dist.version} for dist in metadata.distributions() if dist.metadata.get("Name")]
    components = []
    for package in sorted(packages, key=lambda item: item["name"].lower()):
        name, version = package.get("name"), package.get("version")
        if not name or not version:
            raise ValueError("each SBOM component requires a known package name and version")
        components.append({
            "type": "library",
            "name": name,
            "version": version,
            "purl": f"pkg:pypi/{quote(name.lower().replace('_', '-'), safe='-')}@{quote(version, safe='.-+')}",
            "properties": [{"name": "licenseVerificationStatus", "value": "NOT_VERIFIED"}],
        })
    return {
        "bomFormat": "CycloneDX",
        "specVersion": "1.5",
        "serialNumber": f"urn:uuid:{uuid4()}",
        "version": 1,
        "metadata": {"timestamp": datetime.now(timezone.utc).isoformat(), "tools": [{"name": "farm-twin-make-sbom"}]},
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
