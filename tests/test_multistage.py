import pytest

from farm_twin.research.multistage import plan_tree


def test_tree_shared_history_and_storage_balance():
    histories = (("root", "wet", "end"), ("root", "dry", "end"))
    supply = ((4., 4., 0.), (4., 0., 0.))
    demand = (((2.,), (2.,), (2.,)), ((2.,), (2.,), (2.,)))
    result = plan_tree(histories, supply, demand, (.5, .5), capacity=5, initial=0, efficiency=1)
    assert result.status == "OPTIMAL"
    assert result.deliveries[0][0] == result.deliveries[1][0]
    assert result.objective == pytest.approx(1)
    for s in range(2):
        previous = 0
        for t in range(3):
            assert result.storage[s][t] + result.deliveries[s][t][0] <= previous + supply[s][t] + 1e-7
            previous = result.storage[s][t]


def test_tree_rejects_inconsistent_observations():
    with pytest.raises(ValueError, match="inconsistent"):
        plan_tree((("root",), ("root",)), ((1.,), (2.,)), (((1.,),), ((1.,),)),
                  (.5, .5), capacity=2, initial=0, efficiency=1)
