"""Causal online climatology experts with nested rolling-origin tuning."""
from dataclasses import dataclass
from math import exp, isfinite, sqrt


@dataclass(frozen=True)
class Forecast:
    year: int
    prediction: float
    weights: tuple[float, ...]
    actual: float


def forecasts(annual: dict[int, float], *, windows: tuple[int, ...] = (3, 5, 10, 20, 30),
              rate: float = 0.5, shrinkage: float = 0.1) -> list[Forecast]:
    """Score experts only after issuing each forecast. Missing years reset history."""
    if not windows or len(set(windows)) != len(windows) or min(windows) < 1:
        raise ValueError("distinct positive windows required")
    if not isfinite(rate) or rate < 0 or not 0 <= shrinkage <= 1:
        raise ValueError("invalid learning parameters")
    if any(not isfinite(v) or v < 0 for v in annual.values()):
        raise ValueError("invalid rainfall")
    losses = [0.0] * len(windows)
    results = []
    for year in sorted(annual):
        if not all(y in annual for y in range(year-max(windows), year)):
            losses = [0.0] * len(windows)
            continue
        predictions = [sum(annual[y] for y in range(year-w, year))/w for w in windows]
        # Stable exponential weights, mixed with the longest-window expert.
        best = min(losses)
        raw = [exp(-rate * (loss-best)) for loss in losses]
        weights = [(1-shrinkage)*v/sum(raw) for v in raw]
        weights[windows.index(max(windows))] += shrinkage
        results.append(Forecast(year, sum(w*p for w, p in zip(weights, predictions)),
                                tuple(weights), annual[year]))
        # Normalize squared error by a scale derived only from prior rainfall.
        scale = max(1.0, sum(annual[y] for y in range(year-max(windows), year))/max(windows))
        losses = [loss + ((p-annual[year])/scale)**2 for loss, p in zip(losses, predictions)]
    return results


def nested_evaluation(annual: dict[int, float], *, first_test_year: int,
                      rates: tuple[float, ...] = (0.1, 0.5, 1.0),
                      windows: tuple[int, ...] = (3, 5, 10, 20, 30),
                      min_tuning_years: int = 3) -> dict[str, object]:
    """Select learning rate using only earlier rolling forecasts at each test origin."""
    if not rates or min_tuning_years < 1:
        raise ValueError("rates and positive tuning history required")
    candidates = {rate: forecasts(annual, windows=windows, rate=rate) for rate in rates}
    by_rate = {rate: {f.year: f for f in fs} for rate, fs in candidates.items()}
    rows = []
    for year in sorted(by_rate[rates[0]]):
        if year < first_test_year:
            continue
        past = [y for y in sorted(by_rate[rates[0]]) if y < year]
        if len(past) < min_tuning_years:
            continue
        rate = min(rates, key=lambda r: sum((by_rate[r][y].prediction-annual[y])**2 for y in past))
        fixed = [sum(annual[y] for y in range(year-w, year))/w for w in windows]
        fixed_past = [[sum(annual[y] for y in range(t-w, t))/w for t in past] for w in windows]
        best = min(range(len(windows)), key=lambda i: sum(
            (p-annual[t])**2 for p, t in zip(fixed_past[i], past)))
        rows.append(dict(year=year, rate=rate, prediction=by_rate[rate][year].prediction,
                         baseline=fixed[best], baseline_window=windows[best], actual=annual[year]))
    def rmse(key: str) -> float | None:
        return sqrt(sum((float(r[key])-float(r["actual"]))**2 for r in rows)/len(rows)) if rows else None
    return dict(rows=rows, adaptive_rmse=rmse("prediction"), selected_fixed_rmse=rmse("baseline"))

def compare_histories(annual: dict[int, float], *, windows: tuple[int, ...] = (3, 5, 10, 15, 20, 30),
                      first_test_year: int | None = None) -> dict[str, dict[str, dict[str, float | int | None]]]:
    """Compare fixed histories on shared and window-specific rolling origins."""
    if not windows or len(set(windows)) != len(windows) or min(windows) < 1:
        raise ValueError("distinct positive windows required")
    if any(not isfinite(v) or v < 0 for v in annual.values()):
        raise ValueError("invalid rainfall")
    errors: dict[int, dict[int, float]] = {}
    for window in windows:
        errors[window] = {}
        for year in sorted(annual):
            if first_test_year is not None and year < first_test_year:
                continue
            history = range(year-window, year)
            if all(y in annual for y in history):
                prediction = sum(annual[y] for y in history) / window
                errors[window][year] = prediction - annual[year]
    common = set.intersection(*(set(e) for e in errors.values()))

    def summarize(values: list[float]) -> dict[str, float | int | None]:
        return {"years": len(values), "rmse": sqrt(sum(v*v for v in values)/len(values)) if values else None,
                "bias": sum(values)/len(values) if values else None}

    return {
        "all_eligible": {f"window_{w}": summarize(list(errors[w].values())) for w in windows},
        "common": {f"window_{w}": summarize([errors[w][y] for y in sorted(common)]) for w in windows},
    }

def historical_experts(annual: dict[int, float], *, year: int, half_life: float = 5.) -> dict[str, float] | None:
    """Predict from contiguous prior years only, with explicit history requirements."""
    from math import log
    from statistics import median

    if not isfinite(half_life) or half_life <= 0:
        raise ValueError("positive finite half-life required")
    past = []
    cursor = year - 1
    while cursor in annual:
        value = annual[cursor]
        if not isfinite(value) or value < 0:
            raise ValueError("invalid historical rainfall")
        past.append(value)
        cursor -= 1
    if not past:
        return None
    weights = [exp(-log(2)*i/half_life) for i in range(len(past))]
    result = {
        "expanding": sum(past)/len(past),
        "median": float(median(past)),
        "exponential": sum(w*v for w, v in zip(weights, past))/sum(weights),
    }
    for window in (3, 5, 10, 15, 20, 30):
        if len(past) >= window:
            result[f"window_{window}"] = sum(past[:window])/window
    return result
