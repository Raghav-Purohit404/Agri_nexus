"""Event-based irrigation accounting and finite stochastic planning."""
from dataclasses import dataclass
from itertools import product
from math import isclose, isfinite


@dataclass(frozen=True)
class Turn:
    plot: str
    seconds: float
    flow_l_s: float
    restart_l: float
    power_on: bool = True


@dataclass
class Channel:
    capacity_l: float
    residual_l: float = 0
    active_plot: str | None = None

    def apply(self, turn: Turn) -> tuple[float, float, float]:
        """Return pumped, delivered and retained water. A plot switch drains residual."""
        if (not all(isfinite(v) for v in (self.capacity_l, self.residual_l, turn.seconds, turn.flow_l_s, turn.restart_l))
                or min(self.capacity_l, self.residual_l, turn.seconds, turn.flow_l_s, turn.restart_l) < 0
                or self.residual_l > self.capacity_l or turn.restart_l > self.capacity_l):
            raise ValueError("invalid channel state")
        before = self.residual_l
        pumped = turn.seconds * turn.flow_l_s if turn.power_on else 0.
        lost = 0.
        if turn.power_on and self.active_plot != turn.plot:
            lost += self.residual_l
            self.residual_l = 0.
            self.active_plot = turn.plot
        incoming = pumped + self.residual_l
        refill = min(incoming, max(0., turn.restart_l-self.residual_l)) if turn.power_on else 0.
        retained = min(self.capacity_l, self.residual_l+refill)
        delivered = incoming-retained
        if not turn.power_on:
            delivered = 0.
            retained = self.residual_l
        self.residual_l = retained
        if not isclose(before+pumped, delivered+lost+retained, abs_tol=1e-8):
            raise ArithmeticError("channel volume does not reconcile")
        return pumped, delivered, lost


def schedule(rewards: tuple[tuple[float, ...], ...], available: tuple[bool, ...],
             *, restart_slots: int = 1, oracle: bool = False) -> tuple[float, tuple[int, ...]]:
    """Exact bounded schedule. With oracle=False choose using continuous future availability.

    Each switch or power restoration consumes restart_slots. Rewards are unitless
    marginal slot benefits indexed by cumulative delivered slots per plot.
    """
    if not rewards or not available or restart_slots < 0 or len(available) > 8 or any(len(r) < len(available) for r in rewards):
        raise ValueError("bounded horizon and complete reward curves required")
    from functools import lru_cache
    @lru_cache(None)
    def best(t: int, counts: tuple[int, ...], last: int, warm: int) -> tuple[float, tuple[int, ...]]:
        if t == len(available):
            return 0., ()
        if oracle and not available[t]:
            value, rest = best(t+1, counts, -1, 0)
            return value, (-1,)+rest
        choices = []
        for plot in range(len(rewards)):
            remaining = warm if plot == last else restart_slots
            updated = list(counts)
            gain = 0.
            if remaining:
                remaining -= 1
            else:
                gain = rewards[plot][counts[plot]]
                updated[plot] += 1
            value, rest = best(t+1, tuple(updated), plot, remaining)
            choices.append((gain+value, (plot,)+rest))
        return max(choices, key=lambda pair: pair[0])
    return best(0, (0,)*len(rewards), -1, 0)


def score_schedule(rewards: tuple[tuple[float, ...], ...], available: tuple[bool, ...],
                   actions: tuple[int, ...], restart_slots: int = 1) -> float:
    if len(available) != len(actions) or restart_slots < 0:
        raise ValueError("invalid schedule")
    counts = [0]*len(rewards)
    last, warm, score = -1, 0, 0.
    for on, action in zip(available, actions):
        if not on:
            last, warm = -1, 0
            continue
        if not 0 <= action < len(rewards):
            raise ValueError("invalid plot")
        if action != last:
            warm = restart_slots
        if warm:
            warm -= 1
        else:
            score += rewards[action][counts[action]]
            counts[action] += 1
        last = action
    return score


def exhaustive_schedule(rewards: tuple[tuple[float, ...], ...], available: tuple[bool, ...],
                        restart_slots: int = 1) -> float:
    if len(available) > 8 or not rewards:
        raise ValueError("small nonempty instance required")
    return max(score_schedule(rewards, available, a, restart_slots)
               for a in product(range(len(rewards)), repeat=len(available)))
