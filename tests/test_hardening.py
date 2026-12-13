from __future__ import annotations

import csv
from pathlib import Path
import shutil
import subprocess
from uuid import uuid4

from tools.make_sbom import build_sbom
from tools.licence_audit import find_violations
from tools.gen_release_notes import generate_release_notes


def test_sbom_is_cyclonedx_and_does_not_guess_unknown_licences() -> None:
    sbom = build_sbom([{"name": "sample", "version": "1.0"}])
    assert sbom["bomFormat"] == "CycloneDX"
    assert sbom["components"][0]["name"] == "sample"
    assert sbom["components"][0]["licenses"][0]["license"]["name"] == "NOASSERTION"
    assert sbom["components"][0]["licenses"][0]["license"]["name"] == "NOASSERTION"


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


def test_backup_restore_round_trip_uses_real_postgis(tmp_path: Path) -> None:
    """Exercise the repository backup/restore scripts and verify the isolated restored DB."""
    docker = shutil.which("docker")
    powershell = shutil.which("powershell") or shutil.which("pwsh")
    if docker is None or powershell is None:
        import pytest

        pytest.skip("requires Docker and PowerShell to exercise the PostGIS backup script")
    container = "farm_twin_postgis"
    state = subprocess.run(
        [docker, "inspect", "--format", "{{.State.Running}}", container], capture_output=True, text=True
    )
    if state.returncode != 0 or state.stdout.strip() != "true":
        import pytest

        pytest.skip("requires the live farm_twin_postgis container")

    target = f"ft_restore_test_{uuid4().hex[:12]}"
    backup = tmp_path / "farm_twin-test.dump"
    script = Path("scripts/backup_restore.ps1").resolve()
    try:
        created = subprocess.run(
            [powershell, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(script),
             "-Action", "backup", "-BackupFile", str(backup)],
            capture_output=True, text=True, check=True, timeout=120,
        )
        assert backup.is_file() and backup.stat().st_size > 0, created.stdout + created.stderr
        restored = subprocess.run(
            [powershell, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(script),
             "-Action", "restore", "-BackupFile", str(backup), "-RestoreDatabase", target],
            capture_output=True, text=True, check=True, timeout=180,
        )
        assert "Restore verified:" in restored.stdout
        assert "tables=" in restored.stdout
    finally:
        subprocess.run(
            [docker, "exec", container, "dropdb", "-U", "farm_twin", "--if-exists", target],
            capture_output=True, text=True, check=False, timeout=30,
        )
