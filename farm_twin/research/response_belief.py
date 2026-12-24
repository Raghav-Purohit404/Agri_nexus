"""Discrete response likelihood with refusal and deadline-aware updates."""
from dataclasses import dataclass
from math import isclose, isfinite

from farm_twin.research.response import update_stage


@dataclass(frozen=True)
class ResponseMechanism:
    # P(answer by deadline | stage), and P(report | stage, answered).
    timely: tuple[float, ...]
    report_likelihood: tuple[float, ...]
    burden: float

    def update(self, prior: tuple[float, ...], *, response: str) -> tuple[float, ...]:
        if (len(prior) != len(self.timely) or len(prior) != len(self.report_likelihood)
                or any(not isfinite(v) or not 0 <= v <= 1 for v in (*self.timely, *self.report_likelihood))
                or self.burden < 0 or not isfinite(self.burden)):
            raise ValueError("invalid response mechanism")
        if response in {"refused", "expired", "unknown"}:
            likelihood = [1-p for p in self.timely] if response != "unknown" else list(self.timely)
        elif response == "reported":
            likelihood = [a*b for a, b in zip(self.timely, self.report_likelihood)]
        else:
            raise ValueError("unknown response class")
        if not isclose(sum(prior), 1):
            raise ValueError("invalid prior")
        return update_stage(prior, likelihood)

    def sensitivity(self, prior: tuple[float, ...]) -> dict[str, float]:
        if len(prior) != len(self.timely) or not isclose(sum(prior), 1):
            raise ValueError("invalid prior")
        return {"timely": sum(p*t for p, t in zip(prior, self.timely)), "burden": self.burden}
