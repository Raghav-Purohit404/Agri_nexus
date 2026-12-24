"""Policy replay commits decisions before an independently supplied outcome lookup."""
from collections.abc import Callable
from datetime import datetime

from farm_twin.research.snapshots import Snapshot, snapshot
from farm_twin.research.store import EvidenceStore


def replay(store: EvidenceStore, *, run: str, cutoffs: list[datetime], farm_id: str, scope: str,
           split_id: str, transform_hash: str, policy: Callable[[Snapshot], str],
           outcome: Callable[[int], object]) -> list[tuple[str, object]]:
    if any(a >= b for a, b in zip(cutoffs, cutoffs[1:])):
        raise ValueError("cutoffs must be strictly increasing")
    committed = []
    for i, cutoff in enumerate(cutoffs):
        state = snapshot(store.events(), as_of=cutoff, farm_id=farm_id, consent_scope=scope,
                         split_id=split_id, transform_hash=transform_hash)
        action = policy(state)
        token = store.commit_decision(run, i, state, action)
        committed.append((action, token))
    results = []
    for i, (action, token) in enumerate(committed):
        if not store.verify_decision(run, i, token):
            raise RuntimeError("decision not committed")
        results.append((action, outcome(i)))
    return results
