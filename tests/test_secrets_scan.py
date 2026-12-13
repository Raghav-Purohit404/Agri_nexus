from pathlib import Path

from tools.secrets_scan import find_secrets_in_text, scan_repository


def test_scanner_finds_common_token_without_echoing_value():
    synthetic = "ghp_" + "A" * 36
    assert "github_token" in find_secrets_in_text(f"token = '{synthetic}'")
    assert not find_secrets_in_text("FARM_TWIN_JWT_SECRET=CHANGE_ME_GENERATE_LOCALLY")


def test_repository_scan_reports_no_common_committed_credentials():
    findings = scan_repository(Path(__file__).resolve().parents[1])
    assert findings == []
