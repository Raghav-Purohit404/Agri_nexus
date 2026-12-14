import pytest
from lab_solution import lower_tail_cvar
def test_lower_tail():
 assert lower_tail_cvar([0,10,20,30],.75)==0
 assert lower_tail_cvar([0,10,20,30],.5)==5
 assert lower_tail_cvar([4,4,4],.9)==4
def test_invalid():
 with pytest.raises(ValueError): lower_tail_cvar([], .9)
 with pytest.raises(ValueError): lower_tail_cvar([1,float("nan")],.9)
 with pytest.raises(ValueError): lower_tail_cvar([1],1)
