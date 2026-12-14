import pytest
from lab_solution import skill_score

def test_hand_calculated_scores():
    assert skill_score([0,4],[2,2],[0,4]) == pytest.approx(0.0)
    assert skill_score([2,2],[2,2],[0,4]) == pytest.approx(1.0)
    assert skill_score([0,6],[2,2],[1,3]) < 0

def test_bad_inputs_rejected():
    with pytest.raises(ValueError): skill_score([1],[1,2],[0,0])
    with pytest.raises(ValueError): skill_score([float("nan")],[0],[1])
    with pytest.raises(ValueError): skill_score([0],[0],[0])

