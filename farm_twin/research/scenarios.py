"""Finite scenario grammar and probability-preserving exact enumeration."""
from dataclasses import dataclass
from math import isclose


@dataclass(frozen=True)
class Scenario:
    cuts: tuple[int, ...]
    probability: float

    @property
    def code(self) -> int:
        return sum(bit << (len(self.cuts)-1-i) for i, bit in enumerate(self.cuts))


def decode(code: int, *, boundaries: int, cut_probability: float) -> Scenario:
    if not 1 <= boundaries <= 12 or not 0 <= code < 2**boundaries or not 0 <= cut_probability <= 1:
        raise ValueError("invalid code, dimension or probability")
    bits = tuple((code >> (boundaries-1-i)) & 1 for i in range(boundaries))
    k = sum(bits)
    return Scenario(bits, cut_probability**k * (1-cut_probability)**(boundaries-k))


def enumerate_scenarios(*, boundaries: int = 5, cut_probability: float = .5) -> tuple[Scenario, ...]:
    if not 1 <= boundaries <= 12:
        raise ValueError("bounded enumeration required")
    rows = tuple(decode(code, boundaries=boundaries, cut_probability=cut_probability)
                 for code in range(2**boundaries))
    if not isclose(sum(row.probability for row in rows), 1, abs_tol=1e-10):
        raise ArithmeticError("scenario probabilities do not normalize")
    return rows


def validate_codes(codes: tuple[tuple[int, ...], ...], *, boundaries: int) -> tuple[int, int]:
    valid = [c for c in codes if len(c) == boundaries and all(b in (0, 1) for b in c)]
    return len(codes)-len(valid), len(valid)-len(set(valid))
