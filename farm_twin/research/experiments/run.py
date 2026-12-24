"""Run bounded synthetic research protocols without claiming field validation."""
import argparse
from itertools import combinations_with_replacement
from pathlib import Path
from statistics import mean
from time import perf_counter
from typing import Any

from farm_twin.research.artifacts import RunBundle
from farm_twin.research.collective import Commitment, allocate
from farm_twin.research.contracts import digest
from farm_twin.research.heat import Query, acquisition
from farm_twin.research.irrigation import mask_weights, toy_comparison
from farm_twin.research.stress import first_hit_probability
from farm_twin.research.profiling import Profile


def options() -> list[tuple[int, ...]]:
    return [(x,)+(y,)*5 for x in (2, 5, 8) for y in (1, 3, 5, 7) if y <= x]


def heat_benchmark() -> dict[str, Any]:
    results = []
    for r in (0., .5, .65, .66, .67, 1.):
        action, losses = acquisition(.3, Query(r, .04, ((.5, .5), (.5, .1))), false_alarm=1, miss=4,
                                     forecast_branches=((.5, .15), (.5, .45)))
        results.append(dict(timely=r, action=action.value, losses=losses))
    return {"evidence": "synthetic decision tree", "frontier": results,
            "field_validation": "NOT RUN: independent stage and response records unavailable"}


def pump_benchmark() -> dict[str, Any]:
    cases = [toy_comparison(c, setup=1) for c in combinations_with_replacement(options(), 3)]
    result = []
    for q in (.1, .3, .5, .7, .9):
        w = mask_weights(q)
        diffs = [sum(a*(c-b) for a, b, c in zip(w, row["unbroken"], row["online"])) for row in cases]
        result.append(dict(actual_cut_probability=q, mean_gain=mean(diffs), wins=sum(d > 1e-9 for d in diffs),
                           ties=sum(abs(d) <= 1e-9 for d in diffs), losses=sum(d < -1e-9 for d in diffs)))
    return {"evidence": "synthetic six-slot unitless rewards", "cases": len(cases), "paths": 32,
            "assumed_cut_probability": .5, "setup_slots": 1, "sensitivity": result}


def finance_benchmark() -> dict[str, Any]:
    members = [Commitment("synthetic-a", 60000, 100), Commitment("synthetic-b", 30000, 60),
               Commitment("synthetic-c", 30000, 60)]
    selected, kg, spend = allocate(members, 60000)
    return {"evidence": "synthetic all-or-none feasibility", "selected": selected, "kg": kg,
            "advance_paise": spend, "behavioural_validation": "NOT RUN"}


def stress_benchmark() -> dict[str, Any]:
    cases = [toy_comparison(c, setup=1) for c in combinations_with_replacement(options(), 3)]
    rows = []
    for threshold in (1, 3, 5):
        hits = [sum(o-b >= threshold for o, b in zip(c["oracle"], c["unbroken"])) for c in cases]
        eligible = [h for h in hits if h]
        rows.append(dict(threshold=threshold, eligible=len(eligible), empty=len(hits)-len(eligible),
                         hit_masks=sum(hits), first_hit={str(k): mean(first_hit_probability(h, k) for h in eligible)
                                                        for k in (4, 8, 16, 32)}))
    return {"evidence": "synthetic exhaustive oracle", "cases": len(cases), "masks_per_case": 32,
            "random_without_replacement": rows, "quantum_advantage": "NOT EVALUATED"}


def study_results(study: str, mode: str, seed: int) -> dict[str, Any]:
    if mode not in {"smoke", "development", "benchmark"}:
        raise ValueError("full evaluation requires independent data and a preregistered protocol")
    runners = {"FT01": heat_benchmark, "FT02": pump_benchmark, "FT03": finance_benchmark, "FT04": stress_benchmark}
    if study not in runners:
        raise ValueError("unknown study")
    results = runners[study]()
    repetitions = {"smoke": 1, "development": 3, "benchmark": 10}[mode]
    if study == "FT01":
        from farm_twin.research.heat_study import evaluate_heat
        results["replications"] = [
            {"seed": seed+i, "result": evaluate_heat(seed+i)} for i in range(repetitions)
        ]
    if study == "FT01":
        from farm_twin.research.heat_study import evaluate_heat
        from farm_twin.research.response_belief import ResponseMechanism
        results["synthetic_policy_comparison"] = results["replications"][0]["result"]
        results["response_sensitivity"] = [
            {"timely": r, "mechanism": ResponseMechanism((r, 1-r), (.8, .2), .04).sensitivity((.5, .5))}
            for r in (.1, .3, .5, .7, .9)]
    if study == "FT02":
        from farm_twin.research.mpc import plan_irrigation
        from farm_twin.research.multistage import plan_tree
        results["multistage_storage"] = vars(plan_tree(
            (("root", "wet", "end"), ("root", "dry", "end")),
            ((4., 4., 0.), (4., 0., 0.)),
            (((2.,), (2.,), (2.,)), ((2.,), (2.,), (2.,))),
            (.5, .5), capacity=5, initial=0, efficiency=1))
        results["scenario_mpc"] = vars(plan_irrigation(((1., 1., 1.), (1., 0., 1.)), (.5, .5),
            ((5., 5., 5.), (4., 4., 4.)), refill=1, slot_capacity=6, weights=(1., 1.), risk_weight=.5))
    if study == "FT03":
        import numpy as np
        from farm_twin.research.fpo_milp import FPOInput, optimize_fpo
        data = FPOInput(gaps=(100., 100.), harvest=np.array([[[[3.], [0.]], [[2.], [0.]]]]),
                        price=np.array([[[100.], [100.]]]), probabilities=(1.,), capital=100,
                        credit=0, storage=5, transport=(5., 5.), demand=(3., 2.),
                        payment_delay=1, spoilage=.1, penalty=100)
        results["scenario_milp"] = vars(optimize_fpo(data))
    if study == "FT04":
        import numpy as np
        from farm_twin.research.circuit_experiment import ablation
        from farm_twin.research.stress_study import compare_search
        results["synthetic_search_comparison"] = compare_search(seed)
        counts: np.ndarray[tuple[int, ...], np.dtype[np.float64]] = np.arange(1., 9., dtype=np.float64)
        results["circuit_ablation"] = ablation(counts, bits=3, seeds=(seed,), budget=20)
    results["study"] = study
    results["mode"] = mode
    return results


def run_study(study: str, mode: str, seed: int, output: Path) -> Path:
    if mode not in {"smoke", "development", "benchmark"} or study not in {"FT01", "FT02", "FT03", "FT04"}:
        raise ValueError("unknown study or mode")
    bundle = RunBundle(output, study, dict(mode=mode, seed=seed, protocol_version="synthetic-v2"))
    start = perf_counter()
    profile = Profile()
    results = study_results(study, mode, seed)
    results["compute_seconds"] = perf_counter()-start
    results["process_profile"] = profile.finish()
    return bundle.finish(results, {"synthetic_protocol": digest({"version": "synthetic-v1"})})


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--study", choices=("FT01", "FT02", "FT03", "FT04"), required=True)
    parser.add_argument("--mode", choices=("smoke", "development", "benchmark", "full"), default="smoke")
    parser.add_argument("--seed", type=int, default=20261214)
    parser.add_argument("--output", type=Path, default=Path("artifacts/research"))
    args = parser.parse_args()
    if args.mode == "full":
        parser.error("full evaluation requires preregistered independent data and protocol")
    print(run_study(args.study, args.mode, args.seed, args.output))


if __name__ == "__main__":
    main()
