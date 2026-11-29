from __future__ import annotations

import csv
from pathlib import Path

from tools.make_sbom import build_sbom
from tools.licence_audit import find_violations
from tools.gen_release_notes import generate_release_notes


def test_sbom_is_cyclonedx_and_does_not_guess_unknown_licences() -> None:
    sbom = build_sbom([{"name": "sample", "version": "1.0"}])
    assert sbom["bomFormat"] == "CycloneDX"
    assert sbom["components"][0]["name"] == "sample"
    assert "licenses" not in sbom["components"][0]
    assert {item["name"] for item in sbom["components"][0]["properties"]} >= {"licenseVerificationStatus"}


def test_licence_audit_flags_copyleft_in_runtime_but_allows_process_boundary(tmp_path: Path) -> None:
    csv_path = tmp_path / "licences.csv"
    rows = [
        {"Package_or_Dataset": "bad", "Licence": "AGPL-3.0", "Boundary_Type": "Direct", "Runtime_Path": "Runtime"},
        {"Package_or_Dataset": "separate", "Licence": "EUPL-1.2", "Boundary_Type": "Out-of-process", "Runtime_Path": "Subprocess"},
    ]
    with csv_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    violations = find_violations(csv_path)
    assert len(violations) == 1 and violations[0]["Package_or_Dataset"] == "bad"


def test_release_notes_include_all_four_levels() -> None:
    notes = generate_release_notes(Path("status.yaml"))
    assert "Coded" in notes and "Tested" in notes and "Integrated" in notes and "Validated" in notes
    assert "farm_twin.mlops" in notes
