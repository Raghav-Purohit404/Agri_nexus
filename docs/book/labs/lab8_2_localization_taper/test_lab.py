import pytest
from lab_solution import gaspari_cohn

def test_support_symmetry_and_known_values():
    assert gaspari_cohn(0,1)==pytest.approx(1)
    assert gaspari_cohn(1,1)==pytest.approx(5/24)
    assert gaspari_cohn(2,1)==pytest.approx(0)
    assert gaspari_cohn(-.5,1)==pytest.approx(gaspari_cohn(.5,1))

def test_range_and_invalid_radius_convention():
    for d in [0,.1,.5,1,1.5,2,3]: assert 0<=gaspari_cohn(d,1)<=1
    assert gaspari_cohn(100,0)==pytest.approx(1)
