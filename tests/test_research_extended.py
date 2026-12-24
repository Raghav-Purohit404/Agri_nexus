import numpy as np
import pytest

from farm_twin.research.api import ResearchRequest, research_job
from farm_twin.research.capabilities import crop_capability
from farm_twin.research.control import Channel, Turn, exhaustive_schedule, schedule, score_schedule
from farm_twin.research.quantum_models import baseline_tables, mps_table
from farm_twin.research.recourse import Lot, Supply, solve
from farm_twin.research.scenarios import decode, enumerate_scenarios, validate_codes
from farm_twin.research.search import cross_entropy_search, pairwise_table, search
from farm_twin.research.statistics import moving_block_interval, noninferiority, permutation_p


def test_channel_and_oracle():
    ch = Channel(10)
    assert ch.apply(Turn("a", 3, 2, 10)) == (6, 0, 0)
    assert ch.apply(Turn("a", 3, 2, 10)) == (6, 2, 0)
    assert ch.apply(Turn("b", 1, 2, 10, power_on=False)) == (0, 0, 0)
    assert ch.active_plot == "a" and ch.residual_l == 10
    with pytest.raises(ValueError):
        ch.apply(Turn("a", 1, 2, 11))
    assert ch.apply(Turn("b", 1, 2, 10)) == (2, 0, 10)
    rewards = ((8., 1., 1.), (5., 5., 5.))
    on = (True, False, True)
    value, actions = schedule(rewards, on, oracle=True)
    assert value == exhaustive_schedule(rewards, on)
    assert score_schedule(rewards, on, actions) == value


def test_recourse_and_capabilities():
    plan = solve((Lot("a", 100, 3, 100), Lot("b", 100, 3, 100)),
                 (Supply(.5, (3, 3)), Supply(.5, (3, 3))), capital_paise=100,
                 order_kg=6, receipts_floor_paise=300, capacity_kg=6)
    assert plan and plan.expected_unfilled == 3 and sum(plan.advances) == 100
    assert solve((Lot("a", 100, 3, 100),), (Supply(1, (0,)),), capital_paise=100,
                 order_kg=3, receipts_floor_paise=300, capacity_kg=3) is None
    assert crop_capability("guava").cycles == "multiple"
    assert crop_capability("guava").yield_model == "UNSUPPORTED"


def test_search_and_tensor():
    assert sum(s.probability for s in enumerate_scenarios(cut_probability=.3)) == pytest.approx(1)
    assert decode(19, boundaries=5, cut_probability=.5).code == 19
    assert validate_codes(((0, 1), (0, 1), (2, 0)), boundaries=2) == (1, 1)
    counts = np.arange(1, 9, dtype=float)
    assert np.allclose(mps_table(counts, 3, 4), counts/counts.sum())
    for p in [*baseline_tables(counts, 3).values(), pairwise_table(counts, 3)]:
        assert p.sum() == pytest.approx(1) and np.all(p >= 0)
    result = search(np.ones(8)/8, {1, 2}, budget=8, seed=1, without_replacement=True)
    assert result.unique_failures == 2 and result.duplicates == 0
    adaptive = cross_entropy_search(lambda i: float(i == 7), bits=3, budget=20, seed=2)
    assert adaptive.charged_calls == 20


def test_statistics_and_request():
    assert permutation_p([1, 1], seed=0) == .5
    lo, hi = moving_block_interval([1, 2, 3, 4], block_length=2, seed=1, draws=50)
    assert lo <= hi
    assert noninferiority(-.1, margin=.2) == "PASS"
    assert ResearchRequest(study="FT01").mode == "smoke"
    with pytest.raises(ValueError):
        research_job({"study": "BAD"})
