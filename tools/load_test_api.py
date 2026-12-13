"""Measure API endpoint latency percentiles against a running local service."""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import statistics
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import urlopen


def measure_api(base_url: str, paths: list[str], *, requests_per_path: int = 50, concurrency: int = 10) -> dict[str, Any]:
    if requests_per_path <= 0 or concurrency <= 0 or not paths:
        raise ValueError("paths, request count, and concurrency must be positive")
    measured_started_at = datetime.now(timezone.utc)
    started_perf = time.perf_counter()
    latencies: list[float] = []
    failures: list[dict[str, Any]] = []

    def request(path: str) -> None:
        started = time.perf_counter()
        try:
            with urlopen(base_url.rstrip("/") + "/" + path.lstrip("/"), timeout=15.0) as response:
                latencies.append((time.perf_counter() - started) * 1000)
                if response.status >= 400:
                    failures.append({"path": path, "status_code": response.status})
        except HTTPError as error:
            latencies.append((time.perf_counter() - started) * 1000)
            failures.append({"path": path, "status_code": error.code})
        except (URLError, TimeoutError) as error:
            failures.append({"path": path, "error": type(error).__name__})

    work = (path for path in paths for _ in range(requests_per_path))
    with concurrent.futures.ThreadPoolExecutor(max_workers=concurrency) as pool:
        list(pool.map(request, work))
    duration_seconds = time.perf_counter() - started_perf
    measured_finished_at = datetime.now(timezone.utc)
    ordered = sorted(latencies)

    def percentile(value: float) -> float | None:
        if not ordered:
            return None
        position = (len(ordered) - 1) * value
        lower = int(position)
        upper = min(lower + 1, len(ordered) - 1)
        return ordered[lower] + (ordered[upper] - ordered[lower]) * (position - lower)

    return {
        "base_url": base_url,
        "measured_started_at_utc": measured_started_at.isoformat(),
        "measured_finished_at_utc": measured_finished_at.isoformat(),
        "duration_seconds": duration_seconds,
        "paths": paths,
        "requests_per_path": requests_per_path,
        "concurrency": concurrency,
        "request_count": len(latencies) + sum("error" in item for item in failures),
        "success_count": len(latencies) - sum("status_code" in item for item in failures),
        "failure_count": len(failures),
        "p50_ms": statistics.median(ordered) if ordered else None,
        "p95_ms": percentile(0.95),
        "p99_ms": percentile(0.99),
        "failures": failures,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default=os.environ.get("FARM_TWIN_API_URL", "http://127.0.0.1:8000"))
    parser.add_argument("--requests", type=int, default=50)
    parser.add_argument("--concurrency", type=int, default=10)
    parser.add_argument("--output", default="docs/load_test_result.json")
    args = parser.parse_args()
    result = measure_api(args.url, ["/api/v1/health", "/api/v1/openapi.json"], requests_per_path=args.requests, concurrency=args.concurrency)
    Path(args.output).write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result, sort_keys=True))
    return int(result["failure_count"] > 0)


if __name__ == "__main__":
    raise SystemExit(main())
