"""Rolling-origin regional rainfall comparisons on explicitly supplied annual totals."""
from collections.abc import Mapping
from dataclasses import dataclass
from math import isfinite, sqrt
import json
from pathlib import Path
from hashlib import sha256
from datetime import date


@dataclass(frozen=True)
class AnnualRain:
    region: str
    year: int
    rain_mm: float


def compare_climatologies(records: list[AnnualRain], *, windows: tuple[int, ...] = (3, 5, 10, 30)
                          ) -> dict[str, dict[str, float]]:
    """Score all methods on common years, using only preceding complete years."""
    if not windows or min(windows) < 1 or any(not isfinite(r.rain_mm) or r.rain_mm < 0 for r in records):
        raise ValueError("invalid rainfall records or windows")
    table = {(r.region, r.year): r.rain_mm for r in records}
    if len(table) != len(records):
        raise ValueError("duplicate region-year")
    regions = sorted({r.region for r in records})
    errors: dict[str, list[float]] = {str(w): [] for w in windows}
    errors["pooled"] = []
    for r in records:
        prior = {y: table[(r.region, y)] for y in range(r.year-max(windows), r.year)
                 if (r.region, y) in table}
        if len(prior) != max(windows):
            continue
        for w in windows:
            prediction = sum(prior[y] for y in range(r.year-w, r.year))/w
            errors[str(w)].append(prediction-r.rain_mm)
        pool = [table[(region, y)] for region in regions for y in range(r.year-max(windows), r.year)
                if (region, y) in table]
        errors["pooled"].append(sum(pool)/len(pool)-r.rain_mm)
    return {k: dict(n=float(len(v)), rmse=sqrt(sum(e*e for e in v)/len(v)))
            for k, v in errors.items() if v}


def available_index(values: Mapping[int, tuple[float, int]], *, target: int, issue: int) -> float | None:
    """Index values carry a publication year, independent of their target year."""
    item = values.get(target)
    return item[0] if item and item[1] <= issue else None


def open_meteo_annual(path: Path, region: str) -> tuple[list[AnnualRain], str]:
    raw = path.read_bytes()
    data = json.loads(raw)
    if data["daily_units"]["precipitation_sum"] != "mm":
        raise ValueError("expected precipitation in mm")
    daily = data["daily"]
    if len(daily["time"]) != len(daily["precipitation_sum"]):
        raise ValueError("unaligned daily data")
    years: dict[int, dict[date, float | None]] = {}
    for stamp, rain in zip(daily["time"], daily["precipitation_sum"]):
        day = date.fromisoformat(stamp)
        if day in years.setdefault(day.year, {}) or rain is not None and (not isfinite(rain) or rain < 0):
            raise ValueError("duplicate date or invalid rainfall")
        years[day.year][day] = rain
    records = []
    for year, values in sorted(years.items()):
        days = (date(year+1, 1, 1)-date(year, 1, 1)).days
        if len(values) == days and all(v is not None for v in values.values()):
            records.append(AnnualRain(region, year, sum(v for v in values.values() if v is not None)))
    return records, sha256(raw).hexdigest()

def regional_history_comparison(records: list[AnnualRain], *, windows: tuple[int, ...] = (3, 5, 10, 15, 20, 30),
                                first_test_year: int | None = None) -> dict[str, object]:
    """Evaluate each region independently; never pool unequal origin sets."""
    from farm_twin.research.adaptive_climate import compare_histories

    grouped: dict[str, dict[int, float]] = {}
    for record in records:
        years = grouped.setdefault(record.region, {})
        if record.year in years:
            raise ValueError("duplicate region-year")
        years[record.year] = record.rain_mm
    return {region: compare_histories(years, windows=windows, first_test_year=first_test_year)
            for region, years in sorted(grouped.items())}
