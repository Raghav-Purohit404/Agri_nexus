"""Subdaily volume accounting and small exact irrigation controllers."""
from dataclasses import dataclass
from functools import lru_cache
from itertools import product
from math import isclose


@dataclass(frozen=True)
class Delivery:
    pumped_l: float
    delivered_l: float
    lost_l: float
    storage_l: float


def balance(*, flow_l_s: float, seconds: float, refill_l: float, storage_l: float = 0,
            efficiency: float = 1) -> Delivery:
    if min(flow_l_s, seconds, refill_l, storage_l) < 0 or not 0 <= efficiency <= 1:
        raise ValueError("invalid water balance inputs")
    pumped = flow_l_s * seconds
    refill = min(pumped + storage_l, refill_l)
    useful = pumped + storage_l - refill
    delivered = useful * efficiency
    result = Delivery(pumped, delivered, refill + useful*(1-efficiency), 0)
    if not isclose(pumped + storage_l, result.delivered_l + result.lost_l + result.storage_l, abs_tol=1e-8):
        raise ArithmeticError("water balance failed")
    return result


def run_lengths(mask: tuple[int, ...]) -> tuple[int, ...]:
    if any(bit not in (0, 1) for bit in mask):
        raise ValueError("binary cuts required")
    lengths = [1]
    for cut in mask:
        if cut:
            lengths.append(1)
        else:
            lengths[-1] += 1
    return tuple(lengths)


def toy_comparison(curves: tuple[tuple[int, ...], ...], *, setup: int, assumed_q: float = .5
                   ) -> dict[str, list[float]]:
    """Six-slot unitless reward model, fixed policy evaluated on all 32 paths.

    Decisions occur at restoration. Each run loses `setup` slots on its selected plot.
    """
    if len(curves) != 3 or any(len(c) != 6 for c in curves) or setup not in (0, 1) or not 0 <= assumed_q <= 1:
        raise ValueError("expected three six-slot curves and valid setup and cut probability")

    def step(x: tuple[int, ...], i: int, k: int) -> tuple[tuple[int, ...], int]:
        w = max(k-setup, 0)
        return tuple(v+(w if j == i else 0) for j, v in enumerate(x)), sum(curves[i][x[i]:x[i]+w])

    @lru_cache(None)
    def optimal(x: tuple[int, ...], n: int) -> tuple[float, int]:
        if not n:
            return 0., 0
        scores = []
        for i in range(3):
            value = 0.
            for k in range(1, n+1):
                z, reward = step(x, i, k)
                prob = (1-assumed_q)**(k-1) * (assumed_q if k < n else 1)
                value += prob * (reward + optimal(z, n-k)[0])
            scores.append(value)
        best = max(range(3), key=lambda i: scores[i])
        return scores[best], best

    def policy(x: tuple[int, ...], runs: tuple[int, ...], name: str) -> float:
        if not runs:
            return 0.
        n = sum(runs)
        if name == "online":
            choices = [optimal(x, n)[1]]
        elif name == "greedy":
            choices = [max(range(3), key=lambda i: curves[i][x[i]])]
        elif name == "unbroken":
            choices = [max(range(3), key=lambda i: step(x, i, n)[1])]
        else:
            choices = list(range(3))
        return max(reward + policy(z, runs[1:], name) for i in choices for z, reward in [step(x, i, runs[0])])

    masks = list(product((0, 1), repeat=5))
    return {name: [policy((0, 0, 0), run_lengths(mask), name) for mask in masks]
            for name in ("greedy", "unbroken", "online", "oracle")}


def mask_weights(q: float) -> list[float]:
    if not 0 <= q <= 1:
        raise ValueError("q must be a probability")
    return [q**sum(mask)*(1-q)**(5-sum(mask)) for mask in product((0, 1), repeat=5)]


def survival(runs: list[tuple[float, bool]]) -> list[tuple[float, float]]:
    """Kaplan–Meier at observed times, with True denoting an observed interruption."""
    if any(t < 0 for t, _ in runs):
        raise ValueError("negative run duration")
    s = 1.
    result = []
    for t in sorted({t for t, _ in runs}):
        at_risk = sum(duration >= t for duration, _ in runs)
        cuts = sum(duration == t and observed for duration, observed in runs)
        s *= 1-cuts/at_risk
        result.append((t, s))
    return result
