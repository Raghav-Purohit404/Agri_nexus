"""Small two-stage FPO oracle with shared first-stage advances and dated cash."""
from dataclasses import dataclass
from itertools import product
from math import isclose


@dataclass(frozen=True)
class Lot:
    member: str
    gap_paise: int
    promised_kg: int
    unit_price_paise: int


@dataclass(frozen=True)
class Supply:
    probability: float
    available_kg: tuple[int, ...]


@dataclass(frozen=True)
class Plan:
    advances: tuple[int, ...]
    commitments: tuple[int, ...]
    deliveries: tuple[tuple[int, ...], ...]
    expected_unfilled: float
    expected_net_paise: float
    status: str


def solve(lots: tuple[Lot, ...], scenarios: tuple[Supply, ...], *, capital_paise: int,
          order_kg: int, receipts_floor_paise: int, capacity_kg: int) -> Plan | None:
    """All-or-none commitments, integer kg recourse, complete small-instance enumeration.

    Advances are paid at commitment and deducted exactly once from gross settlement.
    Unit prices are supplied net of variable costs. No future receipts fund advances.
    """
    if (not lots or len(lots) > 8 or not scenarios or len(scenarios) > 32
            or min(capital_paise, order_kg, receipts_floor_paise, capacity_kg) < 0
            or len({lot.member for lot in lots}) != len(lots)
            or any(min(lot.gap_paise, lot.promised_kg, lot.unit_price_paise) < 0 for lot in lots)
            or any(s.probability < 0 or len(s.available_kg) != len(lots) or min(s.available_kg) < 0 for s in scenarios)
            or not isclose(sum(s.probability for s in scenarios), 1)):
        raise ValueError("invalid bounded FPO instance")
    # Bound exhaustive integer recourse to prevent unbounded work.
    if any(lot.promised_kg > 20 for lot in lots) or len(lots) > 4:
        raise ValueError("oracle supports at most four lots and 20 kg per lot")
    best: Plan | None = None
    for chosen in product((0, 1), repeat=len(lots)):
        advances = tuple(lot.gap_paise*x for lot, x in zip(lots, chosen))
        commitments = tuple(lot.promised_kg*x for lot, x in zip(lots, chosen))
        if sum(advances) > capital_paise or sum(commitments) > order_kg:
            continue
        deliveries = []
        expected_unfilled = expected_net = 0.
        feasible = True
        for scenario in scenarios:
            bounds = [min(c, a) for c, a in zip(commitments, scenario.available_kg)]
            # Recover each advance first. With constant unit prices, filling remaining
            # capacity in descending price order is exact for the lexicographic objective.
            minimum = [(a + lot.unit_price_paise - 1)//lot.unit_price_paise
                       if a and lot.unit_price_paise else 0 for lot, a in zip(lots, advances)]
            if (any(a and not lot.unit_price_paise for lot, a in zip(lots, advances))
                    or any(n > b for n, b in zip(minimum, bounds)) or sum(minimum) > capacity_kg):
                feasible = False
                break
            quantities = minimum.copy()
            room = capacity_kg-sum(quantities)
            for i in sorted(range(len(lots)), key=lambda j: lots[j].unit_price_paise, reverse=True):
                extra = min(room, bounds[i]-quantities[i])
                quantities[i] += extra
                room -= extra
            delivery = tuple(quantities)
            gross = sum(n*lot.unit_price_paise for n, lot in zip(delivery, lots))
            settlement = gross-sum(advances)
            net = settlement+sum(advances)
            if net < receipts_floor_paise:
                feasible = False
                break
            deliveries.append(delivery)
            expected_unfilled += scenario.probability*(order_kg-sum(delivery))
            expected_net += scenario.probability*net
        if feasible:
            candidate = Plan(advances, commitments, tuple(deliveries), expected_unfilled, expected_net, "OPTIMAL")
            if best is None or (candidate.expected_unfilled, -candidate.expected_net_paise, sum(advances)) < (
                    best.expected_unfilled, -best.expected_net_paise, sum(best.advances)):
                best = candidate
    return best
