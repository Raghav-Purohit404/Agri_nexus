"""Synthetic blocked heat study with matched latent paths and explicit policy costs."""
from dataclasses import dataclass

import numpy as np

from farm_twin.research.evaluation import paired_interval, probability_scores
from farm_twin.research.heat import Action, Query, acquisition, heat_exposure


@dataclass(frozen=True)
class HeatCase:
    season: str
    region: str
    stage: int
    temperature: tuple[float, ...]
    risk: float
    timely: bool


def synthetic_cases(seed: int, seasons: int = 8, per_season: int = 24) -> list[HeatCase]:
    """Toy distribution with shared season shocks. All constants are synthetic."""
    if seasons < 2 or per_season < 1:
        raise ValueError("at least two seasons and positive cohort size required")
    rng = np.random.default_rng(seed)
    cases = []
    for season in range(seasons):
        shock = rng.normal(0, 2)
        for i in range(per_season):
            stage = int(rng.integers(2, 7))
            path = tuple(float(v) for v in rng.normal(37+shock, 2, 10))
            # A noisy issue-time score is generated separately from the realized path.
            risk = float(np.clip(rng.normal(.3+.06*shock, .12), .02, .98))
            cases.append(HeatCase(str(season), f"region-{i%2}", stage, path, risk, bool(rng.random() < .7)))
    return cases


def evaluate_heat(seed: int) -> dict[str, object]:
    """Illustrative policy exercise. No fitted field probabilities or matched-rate claim."""
    cases = synthetic_cases(seed)
    outcomes = [int(heat_exposure(c.temperature, threshold=39, days=2, start=c.stage-1, end=c.stage+2)) for c in cases]
    methods: dict[str, object] = {}
    losses: dict[str, list[float]] = {}
    for method in ("never_ask", "ask_once", "delay_aware", "perfect_stage"):
        decisions, queries, costs = [], [], []
        for c, y in zip(cases, outcomes):
            # A declared two-branch toy observation model, coherent with issue-time risk.
            p = c.risk
            spread = min(p, 1-p)*.8
            branches = ((.5, p-spread), (.5, p+spread))
            action, _ = acquisition(p, Query(.7, .04, branches), false_alarm=1, miss=4)
            ask = method == "ask_once" or (method == "delay_aware" and action == Action.ASK_FARMER)
            posterior = (branches[c.stage % 2][1] if ask and c.timely else p)
            warn = (bool(y) if method == "perfect_stage" else 1-posterior < 4*posterior)
            decisions.append(warn)
            queries.append(ask)
            costs.append((1 if warn and not y else 4 if y and not warn else 0)+.04*ask)
        positives = sum(outcomes)
        negatives = len(outcomes)-positives
        misses = sum(y and not d for y, d in zip(outcomes, decisions))
        false = sum(not y and d for y, d in zip(outcomes, decisions))
        losses[method] = costs
        methods[method] = dict(misses=misses, positives=positives, false_alarms=false, negatives=negatives,
                               queries=sum(queries), mean_loss=float(np.mean(costs)))
    interval = paired_interval([a-b for a, b in zip(losses["never_ask"], losses["delay_aware"])],
                               [c.season for c in cases], seed=seed)
    return dict(methods=methods, issue_score=probability_scores([c.risk for c in cases], outcomes),
                paired_loss_gain=vars(interval), independent_unit="synthetic season", cases=len(cases),
                caveat="Toy response branches are assumed, not calibrated to real farmer reports")
