from __future__ import annotations

from pathlib import Path

import pytest

from farm_twin.core.config import Settings, validate_startup_environment


def test_settings_load_database_url_from_dotenv(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("FARM_TWIN_DB__URL", raising=False)
    (tmp_path / ".env").write_text(
        "FARM_TWIN_DB__URL=postgresql+psycopg://demo:example@localhost:5432/farm_test\n", encoding="utf-8"
    )
    settings = Settings()
    assert settings.db.url == "postgresql+psycopg://demo:example@localhost:5432/farm_test"


def test_settings_hash_does_not_change_with_database_password() -> None:
    first = Settings(db={"url": "postgresql+psycopg://farm:secret-one@localhost:5432/farm"})
    second = Settings(db={"url": "postgresql+psycopg://farm:secret-two@localhost:5432/farm"})
    assert first.config_hash() == second.config_hash()


def test_startup_environment_reports_names_only_and_fails_required_missing(capsys) -> None:
    configured, missing = validate_startup_environment(
        {"FARM_TWIN_DB__URL": "postgresql://user:never-print-this@localhost/db", "OPENAI_API_KEY": "top-secret"}
    )
    output = capsys.readouterr().out
    assert "FARM_TWIN_DB__URL" in configured
    assert "FARM_TWIN_DB__URL" not in missing
    assert "FARMTWIN_APPROVAL_SECRET" in missing
    assert "never-print-this" not in output
    assert "top-secret" not in output
    assert "OPENAI_API_KEY" in output


def test_startup_environment_reads_dotenv_and_requires_all_local_secrets(tmp_path: Path, monkeypatch, capsys) -> None:
    monkeypatch.chdir(tmp_path)
    required = {
        "FARM_TWIN_DB__URL": "postgresql://db-user:db-secret@localhost/farm",
        "FARM_TWIN_JWT_SECRET": "jwt-secret",
        "FARMTWIN_APPROVAL_SECRET": "approval-secret",
        "FARM_TWIN_AUDIT_KEY": "audit-secret",
        "FARM_TWIN_SESSION_SECRET": "session-secret",
    }
    (tmp_path / ".env").write_text("".join(f"{key}={value}\n" for key, value in required.items()), encoding="utf-8")
    configured, missing = validate_startup_environment()
    output = capsys.readouterr().out
    assert set(required) <= configured
    assert missing == set()
    assert all(value not in output for value in required.values())
