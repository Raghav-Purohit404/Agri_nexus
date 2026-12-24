"""Budgeted local search over a finite scenario grammar."""
from dataclasses import dataclass
from collections.abc import Callable
from itertools import product
from math import isfinite
from time import perf_counter

import numpy as np
from numpy.typing import NDArray
from scipy.optimize import minimize
from scipy.special import logsumexp

Array = NDArray[np.float64]


def pairwise_table(counts: Array, bits: int) -> Array:
    """Maximum entropy pairwise model by exact normalization on small spaces."""
    if not 1 <= bits <= 8 or counts.shape != (2**bits,) or np.any(counts < 0) or counts.sum() <= 0:
        raise ValueError("invalid small count table")
    states = np.array(list(product((0, 1), repeat=bits)), dtype=float)
    features = np.column_stack([states]+[states[:, i]*states[:, j] for i in range(bits) for j in range(i+1, bits)])
    target = (counts+.5)/(counts.sum()+.5*len(counts)) @ features
    def objective(w: Array) -> tuple[float, Array]:
        logits = features @ w
        p = np.exp(logits-logsumexp(logits))
        return float(logsumexp(logits)-target@w+.001*(w@w)), features.T@p-target+.002*w
    fit = minimize(objective, np.zeros(features.shape[1]), jac=True, method="BFGS")
    if not fit.success and np.linalg.norm(fit.jac) > 1e-4:
        raise RuntimeError("pairwise fit failed")
    logits = features @ fit.x
    return np.asarray(np.exp(logits-logsumexp(logits)))


@dataclass(frozen=True)
class Discovery:
    proposals: int
    charged_calls: int
    duplicates: int
    unique_failures: int
    first_hit: int | None
    elapsed_seconds: float


def search(probabilities: Array, failures: set[int], *, budget: int, seed: int,
           without_replacement: bool = False) -> Discovery:
    """Score a frozen proposal distribution against a sealed exact truth set.

    Every proposal is charged, including duplicates. No truth is returned to fitting.
    """
    p = np.asarray(probabilities, dtype=float)
    if (p.ndim != 1 or not len(p) or not np.isfinite(p).all() or np.any(p < 0)
            or not np.isclose(p.sum(), 1) or budget < 0 or any(not 0 <= f < len(p) for f in failures)
            or (without_replacement and budget > np.count_nonzero(p))):
        raise ValueError("invalid search budget, probabilities or truth")
    start = perf_counter()
    codes = np.random.default_rng(seed).choice(len(p), size=budget, replace=not without_replacement, p=p)
    seen: set[int] = set()
    found: set[int] = set()
    first = None
    for i, raw in enumerate(codes, 1):
        code = int(raw)
        seen.add(code)
        if code in failures:
            found.add(code)
            if first is None:
                first = i
    return Discovery(budget, budget, budget-len(seen), len(found), first, perf_counter()-start)


def cross_entropy_search(fitness: Callable[[int], float], *, bits: int, budget: int, seed: int, batch: int = 8) -> Discovery:
    """Adaptive Bernoulli search. Fitness receives only charged codes."""
    if not 1 <= bits <= 10 or budget < 1 or batch < 1:
        raise ValueError("invalid search bounds")
    rng = np.random.default_rng(seed)
    p = np.full(bits, .5)
    seen: set[int] = set()
    hits: set[int] = set()
    first = None
    start = perf_counter()
    for offset in range(0, budget, batch):
        samples = rng.random((min(batch, budget-offset), bits)) < p
        scored = []
        for i, row in enumerate(samples, offset+1):
            code = int(sum(int(b) << (bits-1-j) for j, b in enumerate(row)))
            score = float(fitness(code))
            if not isfinite(score):
                raise ValueError("nonfinite fitness")
            seen.add(code)
            if score > 0:
                hits.add(code)
                first = first or i
            scored.append((score, row))
        elite = sorted(scored, key=lambda x: x[0], reverse=True)[:max(1, len(scored)//4)]
        p = np.clip(.5*p+.5*np.mean([row for _, row in elite], axis=0), .05, .95)
    return Discovery(budget, budget, budget-len(seen), len(hits), first, perf_counter()-start)
