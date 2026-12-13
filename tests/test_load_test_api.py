from tools.load_test_api import measure_api


def test_load_measure_reports_success_percentiles(monkeypatch):
    class Response:
        status = 200
        def __enter__(self): return self
        def __exit__(self, *args): return None

    monkeypatch.setattr("tools.load_test_api.urlopen", lambda *args, **kwargs: Response())
    report = measure_api("http://local", ["health"], requests_per_path=4, concurrency=2)
    assert report["request_count"] == 4
    assert report["success_count"] == 4
    assert report["failure_count"] == 0
    assert report["p95_ms"] >= 0
