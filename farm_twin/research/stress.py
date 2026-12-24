"""Local exact Born circuits and independent small-space stress benchmarks."""
from dataclasses import dataclass
from itertools import product
from math import comb

import numpy as np
from numpy.typing import NDArray
from scipy.optimize import minimize

from farm_twin.research.irrigation import toy_comparison

Array = NDArray[np.float64]


def born_probabilities(angles: Array, *, entangle: bool = True) -> Array:
    """Real RY layers with a nearest-neighbour CNOT chain, MSB first."""
    a = np.asarray(angles, dtype=float)
    if a.ndim != 2 or not 1 <= a.shape[1] <= 10 or not len(a) or not np.isfinite(a).all():
        raise ValueError("finite [depth, qubits] angles required, up to 10 qubits")
    depth, q = a.shape
    state = np.zeros(2**q)
    state[0] = 1
    indices = np.arange(2**q)
    for layer in range(depth):
        for j, theta in enumerate(a[layer]):
            c, s = np.cos(theta/2), np.sin(theta/2)
            v = np.moveaxis(state.reshape((2,)*q), j, 0).reshape(2, -1)
            rotated = np.array([[c, -s], [s, c]]) @ v
            state = np.moveaxis(rotated.reshape((2,)*q), 0, j).reshape(-1)
        if entangle:
            for j in range(q-1):
                state = state[indices ^ (((indices >> (q-1-j)) & 1) << (q-2-j))]
    return np.asarray(state**2, dtype=np.float64)


def sample_born(probabilities: Array, count: int, rng: np.random.Generator, *, noise: float = 0) -> NDArray[np.int64]:
    p = np.asarray(probabilities, dtype=float)
    if p.ndim != 1 or np.any(p < 0) or not np.isclose(p.sum(), 1) or count < 0 or not 0 <= noise <= 1:
        raise ValueError("invalid probability distribution, count or noise")
    # Global depolarizing mixture is an explicit toy noise model.
    return np.asarray(rng.choice(len(p), size=count, p=(1-noise)*p+noise/len(p)), dtype=np.int64)


def fit_born(counts: Array, *, qubits: int, depth: int, seed: int, restarts: int = 2,
             entangle: bool = True, maxiter: int = 80) -> tuple[Array, Array]:
    c = np.asarray(counts, dtype=float)
    if not 1 <= qubits <= 10 or depth < 1 or restarts < 1 or c.shape != (2**qubits,) or np.any(c < 0) or c.sum() <= 0:
        raise ValueError("invalid training counts or circuit configuration")
    target = c/c.sum()
    rng = np.random.default_rng(seed)
    def loss(x: Array) -> float:
        p = born_probabilities(x.reshape(depth, qubits), entangle=entangle)
        return float(-target @ np.log(np.maximum(p, 1e-14)))
    fits = [minimize(loss, rng.uniform(-np.pi, np.pi, depth*qubits), method="L-BFGS-B",
                     options={"maxiter": maxiter}) for _ in range(restarts)]
    best = min(fits, key=lambda result: result.fun)
    angles = np.asarray(best.x, dtype=float).reshape(depth, qubits)
    return angles, born_probabilities(angles, entangle=entangle)


def qasm(angles: Array, *, entangle: bool = True) -> str:
    a = np.asarray(angles, dtype=float)
    born_probabilities(a, entangle=entangle)  # validate shape and values
    depth, q = a.shape
    lines = ['OPENQASM 3.0;', 'include "stdgates.inc";', f'qubit[{q}] q;', f'bit[{q}] c;']
    for layer in range(depth):
        lines.extend(f"ry({theta:.17g}) q[{j}];" for j, theta in enumerate(a[layer]))
        if entangle:
            lines.extend(f"cx q[{j}], q[{j+1}];" for j in range(q-1))
    return "\n".join(lines + ["c = measure q;"]) + "\n"


def first_hit_probability(hits: int, proposals: int, total: int = 32) -> float:
    if not 0 <= hits <= total or not 0 <= proposals <= total:
        raise ValueError("invalid finite population")
    return 1.0 if proposals > total-hits else 1-comb(total-hits, proposals)/comb(total, proposals)


@dataclass(frozen=True)
class Failure:
    mask: int
    regret: float
    mechanism: str


def failure_truth(curves: tuple[tuple[int, ...], ...], *, setup: int, threshold: float) -> list[Failure]:
    """Sealed exact scorer for a fixed simple replanning policy versus a clairvoyant oracle."""
    if threshold <= 0:
        raise ValueError("positive preregistered threshold required")
    rows = toy_comparison(curves, setup=setup)
    return [Failure(i, float(o-b), "avoidable_regret") for i, (b, o) in
            enumerate(zip(rows["unbroken"], rows["oracle"])) if o-b >= threshold]


def classical_tables(counts: Array, qubits: int, smoothing: float = .5) -> dict[str, Array]:
    c = np.asarray(counts, dtype=float)
    if not 1 <= qubits <= 10 or c.shape != (2**qubits,) or np.any(c < 0) or smoothing <= 0:
        raise ValueError("invalid count table")
    p = (c+smoothing)/(c.sum()+smoothing*len(c))
    bits = np.array(list(product((0, 1), repeat=qubits)))
    marg = p @ bits
    independent = np.prod(np.where(bits, marg, 1-marg), axis=1)
    markov = np.where(bits[:, 0], marg[0], 1-marg[0])
    for j in range(1, qubits):
        previous = bits[:, j-1, None] == bits[None, :, j-1]
        same = bits[:, j, None] == bits[None, :, j]
        markov *= ((previous & same) @ p)/(previous @ p)
    return {"uniform": np.ones(len(p))/len(p), "independent": independent, "markov": markov, "table": p}
