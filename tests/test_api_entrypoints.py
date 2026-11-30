"""Entry-point configuration guards for the deployed API and job worker."""
from types import SimpleNamespace

import pytest


def test_runtime_service_factory_is_optional_only_when_unconfigured(monkeypatch: pytest.MonkeyPatch) -> None:
    import farm_twin.api.runtime as runtime

    monkeypatch.delenv("FARM_TWIN_SERVICE_FACTORY", raising=False)
    assert runtime._load_service() is None
    monkeypatch.setenv("FARM_TWIN_SERVICE_FACTORY", "invalid-target")
    with pytest.raises(RuntimeError, match="module:callable"):
        runtime._load_service()

    configured = object()
    monkeypatch.setenv("FARM_TWIN_SERVICE_FACTORY", "configured.module:build")
    monkeypatch.setattr(runtime, "importlib", SimpleNamespace(import_module=lambda _name: SimpleNamespace(build=lambda: configured)))
    assert runtime._load_service() is configured
    monkeypatch.setattr(runtime, "importlib", SimpleNamespace(import_module=lambda _name: SimpleNamespace(build=lambda: None)))
    with pytest.raises(RuntimeError, match="returned None"):
        runtime._load_service()
