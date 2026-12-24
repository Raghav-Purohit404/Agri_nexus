"""Exact small FPO feasibility and settlement accounting in integer paise."""
from dataclasses import dataclass
from itertools import product


@dataclass(frozen=True)
class Commitment:
    member: str
    gap_paise: int
    kg: int


def allocate(members: list[Commitment], budget_paise: int) -> tuple[tuple[str, ...], int, int]:
    if budget_paise < 0 or any(m.gap_paise < 0 or m.kg < 0 for m in members):
        raise ValueError("negative commitment or budget")
    if len({m.member for m in members}) != len(members) or len(members) > 20:
        raise ValueError("unique members and at most 20 for enumeration required")
    best: tuple[int, int, tuple[str, ...]] = (0, 0, ())
    for selected in product((False, True), repeat=len(members)):
        spend = sum(m.gap_paise for m, yes in zip(members, selected) if yes)
        kg = sum(m.kg for m, yes in zip(members, selected) if yes)
        if spend <= budget_paise and (kg, -spend) > best[:2]:
            best = kg, -spend, tuple(m.member for m, yes in zip(members, selected) if yes)
    return best[2], best[0], -best[1]


def cash_gap(obligations: list[tuple[int, int]], inflows: list[tuple[int, int]], *,
             cash: int, credit: int) -> list[tuple[int, int]]:
    """Dates are ordered integer day indices. Return cumulative uncovered obligations by date."""
    if min([cash, credit, *(v for _, v in obligations), *(v for _, v in inflows)]) < 0:
        raise ValueError("negative monetary amount")
    return [(day, max(0, sum(v for d, v in obligations if d <= day)
                      -sum(v for d, v in inflows if d <= day)-cash-credit))
            for day in sorted({d for d, _ in obligations})]


def settle(*, gross: int, advance: int, deductions: int = 0) -> int:
    if min(gross, advance, deductions) < 0 or advance + deductions > gross:
        raise ValueError("settlement exceeds gross receipt")
    return gross - advance - deductions


def inventory_balance(received: int, delivered: int, spoiled: int, remaining: int) -> None:
    if min(received, delivered, spoiled, remaining) < 0 or received != delivered+spoiled+remaining:
        raise ValueError("inventory balance failed")
