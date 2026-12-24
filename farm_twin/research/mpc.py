"""Scenario irrigation MILP with a common first action and scenario recourse.

Volumes are litres, rewards are supplied marginal values. The first slot is
nonanticipative. Later slots assume the scenario is revealed in full.
"""
from dataclasses import dataclass

import numpy as np

from farm_twin.research.optimization import LinearModel


@dataclass(frozen=True)
class MPCResult:
    status: str
    objective: float | None
    first_plot: int | None
    first_litres: float | None
    scenario_litres: tuple[tuple[tuple[float, ...], ...], ...]
    gap: float | None


def plan_irrigation(availability: tuple[tuple[float, ...], ...], probabilities: tuple[float, ...],
                    demand: tuple[tuple[float, ...], ...], *, refill: float, slot_capacity: float,
                    weights: tuple[float, ...], risk_weight: float = 0, alpha: float = .9,
                    seconds: float = 10) -> MPCResult:
    """Minimize weighted unmet demand and optional CVaR of scenario deficit.

    A switch or restoration consumes the supplied refill volume. Capacity is
    shared, so at most one plot can receive water in a slot. Storage is absent.
    """
    n, plots = len(availability), len(demand)
    horizon = len(availability[0]) if n else 0
    if (not 1 <= n <= 32 or not 1 <= plots <= 8 or not 1 <= horizon <= 24
            or len(probabilities) != n or len(weights) != plots
            or any(len(a) != horizon for a in availability)
            or any(len(d) != horizon for d in demand)
            or not np.isfinite([refill, slot_capacity, risk_weight, alpha, *weights, *probabilities,
                                *(v for a in availability for v in a), *(v for d in demand for v in d)]).all()
            or min(refill, slot_capacity, risk_weight, *weights, *probabilities,
                   *(v for a in availability for v in a), *(v for d in demand for v in d)) < 0
            or not np.isclose(sum(probabilities), 1) or not 0 < alpha < 1):
        raise ValueError("invalid bounded MPC inputs")
    if any(a > 1 for scenario in availability for a in scenario):
        raise ValueError("availability must be a fraction of slot capacity")
    m = LinearModel()
    assignments: dict[tuple[int, int, int], int] = {}
    volumes: dict[tuple[int, int, int], int] = {}
    deficits: dict[tuple[int, int, int], int] = {}
    for s in range(n):
        for t in range(horizon):
            active: dict[int, float] = {}
            for p in range(plots):
                key = (s, t, p)
                a = m.variable(upper=1, integer=True)
                v = m.variable(upper=slot_capacity)
                d = m.variable(cost=probabilities[s]*weights[p], upper=demand[p][t])
                assignments[key], volumes[key], deficits[key] = a, v, d
                active[a] = 1
                m.constraint({v: 1, a: -slot_capacity}, upper=0)
                m.constraint({v: 1, d: 1}, lower=demand[p][t])
                start = m.variable(upper=1, integer=True)
                prev = assignments.get((s, t-1, p))
                m.constraint({start: 1, a: -1, **({prev: 1} if prev is not None else {})}, lower=0)
                # A start consumes capacity in this slot, including a restoration.
                m.constraint({v: 1, start: refill}, upper=slot_capacity*availability[s][t])
                if s and t == 0:
                    m.constraint({a: 1, assignments[(0, 0, p)]: -1}, lower=0, upper=0)
                    m.constraint({v: 1, volumes[(0, 0, p)]: -1}, lower=0, upper=0)
            m.constraint(active, upper=1)
    if risk_weight:
        eta = m.variable(cost=risk_weight)
        for s in range(n):
            excess = m.variable(cost=risk_weight*probabilities[s]/(1-alpha))
            row = {deficits[(s, t, p)]: weights[p] for t in range(horizon) for p in range(plots)}
            row[eta], row[excess] = -1, -1
            m.constraint(row, upper=0)
    result = m.solve(seconds=seconds)
    if result.status != "OPTIMAL" or result.values is None:
        return MPCResult(result.status, result.objective, None, None, (), result.gap)
    x = result.values
    first = next((p for p in range(plots) if x[assignments[(0, 0, p)]] > .5), None)
    litres = x[volumes[(0, 0, first)]] if first is not None else 0.
    flows = tuple(tuple(tuple(x[volumes[(s, t, p)]] for p in range(plots))
                        for t in range(horizon)) for s in range(n))
    return MPCResult(result.status, result.objective, first, litres, flows, result.gap)
