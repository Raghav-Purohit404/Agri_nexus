"""Budgeted local Born ablations with paired seeds and explicit resource costs."""
from dataclasses import dataclass
from time import perf_counter, process_time

import numpy as np
from numpy.typing import NDArray
from scipy.optimize import minimize

from farm_twin.research.stress import born_probabilities


@dataclass(frozen=True)
class CircuitFit:
    angles: NDArray[np.float64]
    probabilities: NDArray[np.float64]
    loss: float
    evaluations: int
    seconds: float
    cpu_seconds: float
    converged: bool


def train_circuit(counts: NDArray[np.float64], *, bits: int, depth: int, seed: int,
                  entangle: bool, max_evaluations: int, shots: int | None = None,
                  noise: float = 0) -> CircuitFit:
    if (not 1 <= bits <= 10 or not 1 <= depth <= 8 or max_evaluations < 1
            or counts.shape != (2**bits,) or not np.isfinite(counts).all()
            or np.any(counts < 0) or counts.sum() <= 0 or not 0 <= noise <= 1
            or shots is not None and shots < 1):
        raise ValueError("invalid bounded circuit experiment")
    target = counts/counts.sum()
    rng = np.random.default_rng(seed)
    start, cpu = perf_counter(), process_time()
    evaluations = 0
    best_loss = float("inf")
    best_angles = rng.uniform(-np.pi, np.pi, (depth, bits))

    def objective(flat: NDArray[np.float64]) -> float:
        nonlocal evaluations, best_loss, best_angles
        if evaluations >= max_evaluations:
            return 1e30
        evaluations += 1
        angles = flat.reshape(depth, bits)
        p = (1-noise)*born_probabilities(angles, entangle=entangle)+noise/(2**bits)
        if shots:
            # Common random numbers keep the objective deterministic per candidate.
            shot_rng = np.random.default_rng(seed)
            p = (shot_rng.multinomial(shots, p)+.5)/(shots+.5*len(p))
        loss = float(-target @ np.log(np.maximum(p, 1e-14)))
        if loss < best_loss:
            best_loss, best_angles = loss, angles.copy()
        return loss

    fit = minimize(objective, best_angles.ravel(), method="L-BFGS-B",
                   options={"maxfun": max_evaluations, "maxiter": max_evaluations})
    p = (1-noise)*born_probabilities(best_angles, entangle=entangle)+noise/(2**bits)
    return CircuitFit(best_angles, p, best_loss, evaluations, perf_counter()-start,
                      process_time()-cpu, bool(fit.success and evaluations < max_evaluations))


def ablation(counts: NDArray[np.float64], *, bits: int, seeds: tuple[int, ...], budget: int) -> list[dict[str, object]]:
    if not seeds:
        raise ValueError("at least one seed required")
    rows: list[dict[str, object]] = []
    for seed in seeds:
        for depth in (1, 2):
            for entangle in (False, True):
                for noise in (0., .05):
                    for shots in (None, 256):
                        fit = train_circuit(counts, bits=bits, depth=depth, seed=seed, entangle=entangle,
                                            max_evaluations=budget, noise=noise, shots=shots)
                        rows.append(dict(seed=seed, depth=depth, entangle=entangle, noise=noise, shots=shots,
                                         loss=fit.loss, evaluations=fit.evaluations, seconds=fit.seconds,
                                         cpu_seconds=fit.cpu_seconds, converged=fit.converged))
    return rows
