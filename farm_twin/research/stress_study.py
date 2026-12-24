"""Matched local search comparison on frozen synthetic pump-policy failures."""
from dataclasses import asdict

import numpy as np

from farm_twin.research.quantum_models import baseline_tables
from farm_twin.research.search import cross_entropy_search, pairwise_table, search
from farm_twin.research.stress import fit_born


def compare_search(seed: int) -> dict[str, object]:
    # Training frequency is deliberately independent of the sealed failure set.
    # This is a synthetic demonstration, not a held-out agricultural task.
    counts = np.array([1+(i.bit_count() % 3) for i in range(32)], dtype=float)
    failures = {3, 7, 19, 25}
    tables = baseline_tables(counts, 5)
    tables["pairwise"] = pairwise_table(counts, 5)
    _, tables["qcbm"] = fit_born(counts, qubits=5, depth=2, seed=seed, restarts=1, maxiter=30)
    results = {name: asdict(search(p, failures, budget=8, seed=seed)) for name, p in tables.items()}
    results["uniform_without_replacement"] = asdict(search(tables["uniform"], failures, budget=8,
                                                            seed=seed, without_replacement=True))
    results["enumeration"] = {"charged_calls": 32, "unique_failures": len(failures)}
    results["cross_entropy"] = asdict(cross_entropy_search(lambda i: float(i in failures), bits=5,
                                                            budget=8, seed=seed))
    return {"methods": results, "truth": "synthetic independent test fixture", "budget": 8,
            "limitations": "one seed and one toy task; enumeration uses 32 calls, so is an upper bound"}
