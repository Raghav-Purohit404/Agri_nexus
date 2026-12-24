"""Two-stage, multi-period FPO inventory and liquidity optimization.

All money is in paise and quantities in kg. Prices are supplied per scenario.
Advances are first-stage decisions, with scenario-specific repayment from sales.
"""
from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from farm_twin.research.optimization import LinearModel


@dataclass(frozen=True)
class FPOInput:
    gaps: tuple[float, ...]
    # [scenario, member, period, grade]
    harvest: NDArray[np.float64]
    price: NDArray[np.float64]  # [scenario, period, grade], net paise/kg
    probabilities: tuple[float, ...]
    capital: float
    credit: float
    storage: float
    transport: tuple[float, ...]
    demand: tuple[float, ...]
    payment_delay: int
    spoilage: float
    penalty: float
    risk_weight: float = 0
    alpha: float = .9
    borrowing_cost: float = 0
    grade_transition: NDArray[np.float64] | None = None
    # Optional supplied costs and indivisible shipment sizes. None leaves these
    # extensions out of the model.
    transport_cost: tuple[float, ...] | None = None  # paise/kg, paid on dispatch
    lot_kg: tuple[float, ...] | None = None  # one shipment size per grade


@dataclass(frozen=True)
class FPOResult:
    status: str
    advances: tuple[float, ...] | None
    objective: float | None
    gap: float | None
    borrowing: float | None = None
    sales_kg: tuple[tuple[tuple[tuple[float, ...], ...], ...], ...] = ()
    inventory_kg: tuple[tuple[tuple[tuple[float, ...], ...], ...], ...] = ()
    transport_paise: tuple[float, ...] = ()


def optimize_fpo(data: FPOInput, *, seconds: float = 10) -> FPOResult:
    h, price = np.asarray(data.harvest), np.asarray(data.price)
    if h.ndim != 4:
        raise ValueError("harvest requires scenario, member, period and grade axes")
    scenarios, members, periods, grades = h.shape
    if (not 1 <= scenarios <= 16 or not 1 <= members <= 20 or not 1 <= periods <= 12
            or not 1 <= grades <= 4 or price.shape != (scenarios, periods, grades)
            or len(data.gaps) != members or len(data.probabilities) != scenarios
            or len(data.transport) != periods or len(data.demand) != periods
            or data.payment_delay < 0 or not 0 <= data.spoilage <= 1
            or not 0 < data.alpha < 1 or data.risk_weight < 0 or data.borrowing_cost < 0
            or any(not np.isfinite(g) or g != int(g) for g in data.gaps)
            or not np.isclose(sum(data.probabilities), 1)
            or any(not np.isfinite(x).all() or np.any(x < 0) for x in
                   (h, price, np.asarray(data.gaps), np.asarray(data.probabilities),
                    np.asarray(data.transport), np.asarray(data.demand),
                    np.asarray([data.capital, data.credit, data.storage, data.penalty,
                                data.risk_weight, data.borrowing_cost])))):
        raise ValueError("invalid bounded FPO inputs")
    transition = np.eye(grades)*(1-data.spoilage) if data.grade_transition is None else np.asarray(data.grade_transition)
    if (transition.shape != (grades, grades) or not np.isfinite(transition).all() or np.any(transition < 0)
            or np.any(transition.sum(axis=1) > 1+1e-9)):
        raise ValueError("invalid substochastic grade transition")
    if data.transport_cost is not None and (
        len(data.transport_cost) != periods or not np.isfinite(data.transport_cost).all()
        or min(data.transport_cost) < 0
    ):
        raise ValueError("invalid transport costs")
    if data.lot_kg is not None and (
        len(data.lot_kg) != grades or not np.isfinite(data.lot_kg).all() or min(data.lot_kg) <= 0
        or not np.allclose(price * np.asarray(data.lot_kg), np.rint(price * np.asarray(data.lot_kg)),
                           rtol=0, atol=1e-8)
        or (data.transport_cost is not None and not np.allclose(
            np.outer(data.transport_cost, data.lot_kg), np.rint(np.outer(data.transport_cost, data.lot_kg)),
            rtol=0, atol=1e-8))
    ):
        raise ValueError("lots must have positive sizes and integer-paise prices and costs")
    transport_cost = data.transport_cost or (0.,) * periods
    m = LinearModel()
    active = [m.variable(integer=True, upper=1) for _ in range(members)]
    advance = [m.variable(upper=g, integer=True) for g in data.gaps]
    for i, gap in enumerate(data.gaps):
        m.constraint({advance[i]: 1, active[i]: -gap}, lower=0, upper=0)
    borrowing = m.variable(cost=data.borrowing_cost, upper=data.credit)
    m.constraint({**{a: 1 for a in advance}, borrowing: -1}, upper=data.capital)
    eta = m.variable(cost=data.risk_weight) if data.risk_weight else None
    scenario_sales = []
    scenario_inventory = []
    for s in range(scenarios):
        sales: dict[tuple[int, int, int], int] = {}
        inventory: dict[tuple[int, int, int], int] = {}
        for t in range(periods):
            for i in range(members):
                for g in range(grades):
                    key = (i, t, g)
                    sold = m.variable(cost=data.probabilities[s]*(transport_cost[t]-float(price[s, t, g])))
                    if data.lot_kg is not None:
                        lots = m.variable(integer=True)
                        m.constraint({sold: 1, lots: -data.lot_kg[g]}, lower=0, upper=0)
                    stock = m.variable()
                    sales[key], inventory[key] = sold, stock
                    row: dict[int, float] = {sold: 1, stock: 1, active[i]: -float(h[s, i, t, g])}
                    if t:
                        for prior in range(grades):
                            row[inventory[(i, t-1, prior)]] = -float(transition[prior, g])
                    m.constraint(row, lower=0, upper=0)
            m.constraint({v: 1 for (i, tt, g), v in inventory.items() if tt == t}, upper=data.storage)
            m.constraint({v: 1 for (i, tt, g), v in sales.items() if tt == t}, upper=data.transport[t])
            shortage = m.variable(cost=data.probabilities[s]*data.penalty, upper=data.demand[t])
            m.constraint({**{v: 1 for (i, tt, g), v in sales.items() if tt == t}, shortage: 1},
                         lower=data.demand[t], upper=data.demand[t])
        # Recover each member's advance from that member's realized sales.
        for i in range(members):
            row = {sales[(i, t, g)]: float(price[s, t, g])-transport_cost[t]
                   for t in range(periods) for g in range(grades)}
            row[advance[i]] = -1
            m.constraint(row, lower=0)
        # Cash at each deadline includes only receipts whose delay has elapsed.
        for t in range(periods):
            row = {a: 1.0 for a in advance}
            row[borrowing] = data.borrowing_cost-1
            for i in range(members):
                for tt in range(t+1):
                    for g in range(grades):
                        row[sales[(i, tt, g)]] = transport_cost[tt]
                for tt in range(max(0, t-data.payment_delay+1)):
                    for g in range(grades):
                        row[sales[(i, tt, g)]] -= float(price[s, tt, g])
            m.constraint(row, upper=data.capital)
        # After the last delayed receipt, the loan principal and fee are due.
        closing = {a: 1.0 for a in advance}
        closing[borrowing] = data.borrowing_cost
        for (i, t, g), variable in sales.items():
            closing[variable] = transport_cost[t]-float(price[s, t, g])
        m.constraint(closing, upper=data.capital)
        if eta is not None:
            excess = m.variable(cost=data.risk_weight*data.probabilities[s]/(1-data.alpha))
            losses = {v: transport_cost[t]-float(price[s, t, g]) for (i, t, g), v in sales.items()}
            # CVaR of revenue shortfall relative to the maximum quoted demand value.
            reference = sum(data.demand[t]*float(np.max(price[s, t])) for t in range(periods))
            losses[eta], losses[excess] = -1, -1
            m.constraint(losses, upper=-reference)
        scenario_sales.append(sales)
        scenario_inventory.append(inventory)
    result = m.solve(seconds=seconds)
    if result.status != "OPTIMAL" or result.values is None:
        return FPOResult(result.status, None, result.objective, result.gap)
    values = result.values
    def quantities(indices: list[dict[tuple[int, int, int], int]]) -> tuple[tuple[tuple[tuple[float, ...], ...], ...], ...]:
        return tuple(tuple(tuple(tuple(values[index[(i, t, g)]] for g in range(grades))
                                 for t in range(periods)) for i in range(members)) for index in indices)
    sold_values = quantities(scenario_sales)
    return FPOResult(result.status, tuple(values[a] for a in advance), result.objective, result.gap,
                     values[borrowing], sold_values, quantities(scenario_inventory),
                     tuple(sum(sold_values[s][i][t][g]*transport_cost[t]
                               for i in range(members) for t in range(periods) for g in range(grades))
                           for s in range(scenarios)))
