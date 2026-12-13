from datetime import date

import httpx
import pytest

from farm_twin.core.errors import MissingDataError
from farm_twin.data.providers.market_providers import AgmarknetProvider
from farm_twin.data.providers.weather_providers import ImdFileProvider, OpenMeteoProvider


def test_open_meteo_retries_transient_network_errors_and_preserves_missing(monkeypatch):
    calls = []

    class Response:
        def raise_for_status(self):
            return None

        def json(self):
            return {"daily": {"time": ["2026-01-01"], "temperature_2m_max": [None]}}

    def request(*args, **kwargs):
        calls.append(1)
        if len(calls) < 3:
            raise httpx.ConnectTimeout("temporary")
        return Response()

    monkeypatch.setattr("farm_twin.data.providers.base.httpx.get", request)
    monkeypatch.setattr("farm_twin.data.providers.base.time.sleep", lambda _: None)
    frame = OpenMeteoProvider().fetch_daily(73.0, 26.0, date(2026, 1, 1), date(2026, 1, 1))
    assert len(calls) == 3
    assert frame.rows[0]["tmax_c"] is None
    assert frame.provenance["tmax_c"][0].prov.source.value == "MISSING"
    assert frame.dataset_id


def test_agmarknet_and_imd_are_explicitly_not_configured_without_inputs(monkeypatch, tmp_path):
    monkeypatch.delenv("AGMARKNET_RESOURCE_ID", raising=False)
    monkeypatch.delenv("AGMARKNET_API_KEY", raising=False)
    with pytest.raises(MissingDataError, match="resource ID"):
        AgmarknetProvider().fetch_prices("wheat", "unknown", date(2026, 1, 1), date(2026, 1, 2))
    provider = ImdFileProvider(str(tmp_path))
    assert provider.status == "NOT_CONFIGURED"
    with pytest.raises(MissingDataError, match="NOT_CONFIGURED"):
        provider.fetch_daily(73, 26, date(2026, 1, 1), date(2026, 1, 2))
