from collections.abc import Callable
def run_toy_protocols(prior_sampler: Callable, simulator: Callable, diagnostic: Callable, seed: int) -> dict[str, object]:
    """Run deterministic generic callbacks and return a synthetic-only report."""
    raise NotImplementedError
