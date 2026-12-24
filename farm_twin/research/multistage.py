"""Finite-tree irrigation with node-measurable decisions and explicit storage.

Each scenario supplies its observed history labels at each slot. Scenarios
sharing a label must share the entire history. Supply and demand are known
at the start of each slot. Volumes are litres, losses are fractions.
"""
from dataclasses import dataclass

import numpy as np

from farm_twin.research.optimization import LinearModel


@dataclass(frozen=True)
class TreePlan:
    status: str
    objective: float | None
    deliveries: tuple[tuple[tuple[float, ...], ...], ...]
    storage: tuple[tuple[float, ...], ...]


def plan_tree(histories: tuple[tuple[str, ...], ...], supply: tuple[tuple[float, ...], ...],
              demand: tuple[tuple[tuple[float, ...], ...], ...], probabilities: tuple[float, ...],
              *, capacity: float, initial: float, efficiency: float, seconds: float = 10) -> TreePlan:
    """Minimize expected unmet litres with one decision per information node."""
    n = len(histories)
    horizon = len(histories[0]) if n else 0
    plots = len(demand[0][0]) if demand and demand[0] else 0
    if not (1 <= n <= 32 and 1 <= horizon <= 24 and 1 <= plots <= 8):
        raise ValueError("tree exceeds supported bounds")
    if (len(supply) != n or len(demand) != n or len(probabilities) != n
            or any(len(x) != horizon for x in (*histories, *supply, *demand))
            or any(len(v) != plots for s in demand for v in s)):
        raise ValueError("unaligned tree dimensions")
    nums = [capacity, initial, efficiency, seconds, *probabilities,
            *(v for s in supply for v in s), *(v for s in demand for t in s for v in t)]
    if (not np.isfinite(nums).all() or min(nums) < 0 or not 0 < efficiency <= 1
            or initial > capacity or seconds <= 0 or not np.isclose(sum(probabilities), 1)):
        raise ValueError("invalid tree quantities")
    model = LinearModel()
    nodes: dict[tuple[str, ...], tuple[int, int, tuple[int, ...]]] = {}
    for s, history in enumerate(histories):
        for t in range(horizon):
            key = history[:t+1]
            if key in nodes:
                other = next(i for i in range(s) if histories[i][:t+1] == key)
                if supply[other][t] != supply[s][t] or demand[other][t] != demand[s][t]:
                    raise ValueError("shared node has inconsistent observed inputs")
                continue
            probability = sum(p for h, p in zip(histories, probabilities) if h[:t+1] == key)
            before = model.variable(upper=capacity)
            after = model.variable(upper=capacity)
            flows = tuple(model.variable(upper=v, cost=-probability) for v in demand[s][t])
            # Spill is allowed when incoming water exceeds available storage.
            spill = model.variable()
            balance = {after: 1., before: -1., spill: 1., **{v: 1/efficiency for v in flows}}
            model.constraint(balance, lower=supply[s][t], upper=supply[s][t])
            if t:
                model.constraint({before: 1., nodes[key[:-1]][1]: -1.}, lower=0, upper=0)
            else:
                model.constraint({before: 1.}, lower=initial, upper=initial)
            nodes[key] = before, after, flows
    solution = model.solve(seconds=seconds)
    if solution.status != "OPTIMAL" or solution.values is None:
        return TreePlan(solution.status, None, (), ())
    x = solution.values
    deliveries = tuple(tuple(tuple(x[v] for v in nodes[h[:t+1]][2]) for t in range(horizon))
                       for h in histories)
    storage = tuple(tuple(x[nodes[h[:t+1]][1]] for t in range(horizon)) for h in histories)
    unmet = sum(p*(sum(v for slot in d for v in slot)-sum(v for slot in f for v in slot))
                for p, d, f in zip(probabilities, demand, deliveries))
    return TreePlan(solution.status, unmet, deliveries, storage)
