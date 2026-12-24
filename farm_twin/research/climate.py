"""Causal daily climate features. Missing values propagate through full windows."""
from datetime import date, datetime
from math import exp, isfinite
from zoneinfo import ZoneInfo


def agricultural_day(timestamp: datetime, zone: str = "Asia/Kolkata") -> date:
    if timestamp.utcoffset() is None:
        raise ValueError("timezone required")
    return timestamp.astimezone(ZoneInfo(zone)).date()


def daily_features(rain: list[float | None], tmax: list[float | None], *, window: int,
                   heat_threshold: float, dry_threshold: float) -> list[dict[str, float | None]]:
    if len(rain) != len(tmax) or window < 1 or dry_threshold < 0:
        raise ValueError("invalid aligned daily series")
    if any(v is not None and not isfinite(v) for v in [*rain, *tmax]) or any(
            v is not None and v < 0 for v in rain):
        raise ValueError("invalid climate observation")
    heat_run: float | None = 0
    dry_run: float | None = 0
    result = []
    for i, (r, t) in enumerate(zip(rain, tmax)):
        heat_run = None if t is None else ((heat_run+1) if heat_run is not None else None) if t > heat_threshold else 0
        dry_run = None if r is None else ((dry_run+1) if dry_run is not None else None) if r < dry_threshold else 0
        start = i-window+1
        values = rain[start:i+1] if start >= 0 else []
        total = sum(v for v in values if v is not None) if len(values) == window and None not in values else None
        result.append(dict(rain_total=total, tmax=t, heat_run=heat_run, dry_run=dry_run))
    return result


def vapour_pressure_deficit(temp_c: float, relative_humidity: float) -> float:
    """Approximate saturation deficit in kPa using the FAO-56 vapour pressure expression."""
    if not isfinite(temp_c) or not -50 <= temp_c <= 60 or not 0 <= relative_humidity <= 100:
        raise ValueError("temperature or relative humidity outside supported range")
    return .6108*exp(17.27*temp_c/(temp_c+237.3))*(1-relative_humidity/100)


def rolling_origin_climatology(annual: dict[int, float], *, years: int) -> dict[int, float]:
    if years < 1 or not all(isfinite(v) and v >= 0 for v in annual.values()):
        raise ValueError("invalid rainfall totals")
    return {year: sum(annual[y] for y in range(year-years, year))/years for year in sorted(annual)
            if all(y in annual for y in range(year-years, year))}
