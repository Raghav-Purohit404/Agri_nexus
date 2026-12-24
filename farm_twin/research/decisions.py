"""Finite-horizon information acquisition with explicit deadline fallback."""
from dataclasses import dataclass
from functools import lru_cache
from math import isclose

from farm_twin.research.heat import bayes_risk


@dataclass(frozen=True)
class Branch:
    weight: float
    risk: float
    next_node: str | None = None


@dataclass(frozen=True)
class Information:
    name: str
    cost: float
    timely: float
    branches: tuple[Branch, ...]


@dataclass(frozen=True)
class Node:
    risk: float
    options: tuple[Information, ...] = ()


def solve_tree(nodes: dict[str, Node], root: str, *, horizon: int, false_alarm: float,
               miss: float) -> tuple[str, float]:
    """One information action per node, followed by an immediate decision at expiry.

    Branch risks must average to the current risk. Late responses use the current
    Bayes action. Horizon counts information requests or forecast updates.
    """
    if horizon < 0 or root not in nodes:
        raise ValueError("invalid root or horizon")
    @lru_cache(None)
    def visit(key: str, remaining: int) -> tuple[str, float]:
        node = nodes[key]
        immediate = bayes_risk(node.risk, false_alarm, miss)
        action = "WARN_NOW" if false_alarm*(1-node.risk) < miss*node.risk else "DO_NOT_WARN"
        best = (action, immediate)
        if not remaining:
            return best
        for option in node.options:
            if (not 0 <= option.timely <= 1 or option.cost < 0 or not option.branches
                    or any(b.weight < 0 or not 0 <= b.risk <= 1 for b in option.branches)
                    or not isclose(sum(b.weight for b in option.branches), 1, abs_tol=1e-9)
                    or not isclose(sum(b.weight*b.risk for b in option.branches), node.risk, abs_tol=1e-9)):
                raise ValueError("incoherent information branches")
            future = 0.
            for branch in option.branches:
                if branch.next_node is not None:
                    if branch.next_node not in nodes or not isclose(nodes[branch.next_node].risk, branch.risk):
                        raise ValueError("inconsistent child risk")
                    loss = visit(branch.next_node, remaining-1)[1]
                else:
                    loss = bayes_risk(branch.risk, false_alarm, miss)
                future += branch.weight*loss
            loss = option.cost+option.timely*future+(1-option.timely)*immediate
            if loss < best[1]-1e-12:
                best = option.name, loss
        return best
    return visit(root, horizon)
