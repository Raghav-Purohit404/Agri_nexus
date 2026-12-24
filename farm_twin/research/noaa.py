"""NOAA PSL monthly Niño 3.4 current-vintage import with offline cache."""
import csv
from datetime import date, datetime, timezone
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path

import httpx
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

NINO34_URL = "https://psl.noaa.gov/data/timeseries/month/data/nino34.long.anom.csv"


def parse_nino34(raw: str) -> list[tuple[date, float | None]]:
    reader = csv.reader(StringIO(raw))
    header = next(reader, [])
    if len(header) != 2 or header[0].strip() != "Date" or "NINA34" not in header[1]:
        raise ValueError("unexpected NOAA index header")
    rows: list[tuple[date, float | None]] = []
    for row in reader:
        if len(row) != 2:
            raise ValueError("unexpected NOAA row")
        day, value = date.fromisoformat(row[0].strip()), float(row[1])
        if day.day != 1 or rows and day <= rows[-1][0]:
            raise ValueError("monthly dates must be ordered and unique")
        import math
        if not math.isfinite(value):
            raise ValueError("nonfinite index")
        rows.append((day, None if value == -99.99 else value))
    return rows


@retry(retry=retry_if_exception_type((httpx.TimeoutException, httpx.TransportError)),
       stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=8), reraise=True)
def _download() -> bytes:
    response = httpx.get(NINO34_URL, timeout=20, follow_redirects=True)
    response.raise_for_status()
    return response.content


def nino34_cache(directory: Path, *, offline_hash: str | None = None) -> dict[str, object]:
    directory.mkdir(parents=True, exist_ok=True)
    if offline_hash is not None:
        if len(offline_hash) != 64 or any(c not in "0123456789abcdef" for c in offline_hash):
            raise ValueError("invalid content hash")
        raw = (directory / f"{offline_hash}.csv").read_bytes()
        if sha256(raw).hexdigest() != offline_hash:
            raise ValueError("cached content mismatch")
        meta = json.loads((directory / f"{offline_hash}.json").read_text(encoding="utf8"))
    else:
        raw = _download()
        fingerprint = sha256(raw).hexdigest()
        meta = dict(sha256=fingerprint, source=NINO34_URL, retrieved_at=datetime.now(timezone.utc).isoformat(),
                    unit="degC", temporal_resolution="monthly", vintage="current retrospective analysis")
        parse_nino34(raw.decode("utf8"))
        (directory / f"{fingerprint}.csv").write_bytes(raw)
        (directory / f"{fingerprint}.json").write_text(json.dumps(meta, indent=2), encoding="utf8")
    return dict(metadata=meta, rows=parse_nino34(raw.decode("utf8")))
