"""Finite scenario linear optimization using SciPy's bundled HiGHS solver."""
from dataclasses import dataclass
from collections.abc import Mapping

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import coo_matrix


@dataclass(frozen=True)
class Solution:
    status: str
    objective: float | None
    values: tuple[float, ...] | None
    gap: float | None


class LinearModel:
    def __init__(self) -> None:
        self.cost: list[float] = []
        self.lower: list[float] = []
        self.upper: list[float] = []
        self.integer: list[int] = []
        self.rows: list[dict[int, float]] = []
        self.row_lower: list[float] = []
        self.row_upper: list[float] = []

    def variable(self, *, cost: float = 0, lower: float = 0, upper: float = np.inf,
                 integer: bool = False) -> int:
        if not np.isfinite(cost) or np.isnan(lower) or np.isnan(upper) or lower > upper:
            raise ValueError("invalid variable bounds")
        i = len(self.cost)
        self.cost.append(cost)
        self.lower.append(lower)
        self.upper.append(upper)
        self.integer.append(int(integer))
        return i

    def constraint(self, row: Mapping[int, float], *, lower: float = -np.inf, upper: float = np.inf) -> None:
        if lower > upper or any(i < 0 or i >= len(self.cost) or not np.isfinite(v) for i, v in row.items()):
            raise ValueError("invalid constraint")
        self.rows.append(dict(row))
        self.row_lower.append(lower)
        self.row_upper.append(upper)

    def solve(self, *, seconds: float = 10, gap: float = .001) -> Solution:
        if seconds <= 0 or not 0 <= gap < 1 or not self.cost:
            raise ValueError("invalid solver budget")
        triples = [(r, c, v) for r, row in enumerate(self.rows) for c, v in row.items()]
        matrix = coo_matrix(([v for _, _, v in triples],
                             ([r for r, _, _ in triples], [c for _, c, _ in triples])),
                            shape=(len(self.rows), len(self.cost))).tocsc()
        constraints = LinearConstraint(matrix, self.row_lower, self.row_upper)
        result = milp(np.asarray(self.cost), integrality=np.asarray(self.integer),
                      bounds=Bounds(self.lower, self.upper), constraints=constraints,
                      options={"time_limit": seconds, "mip_rel_gap": gap})
        status = {0: "OPTIMAL", 1: "LIMIT", 2: "INFEASIBLE", 3: "UNBOUNDED", 4: "ERROR"}.get(result.status, "ERROR")
        # A limited solve may have a feasible incumbent. Never expose it as optimal.
        if result.x is None:
            return Solution(status, None, None, None)
        return Solution(status, float(result.fun), tuple(map(float, result.x)),
                        float(result.mip_gap) if getattr(result, "mip_gap", None) is not None else None)
