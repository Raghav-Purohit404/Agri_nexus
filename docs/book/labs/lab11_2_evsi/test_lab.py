import numpy as np
import pytest
from lab_solution import evsi
def test_uninformative_and_informative_signals():
 p=[.5,.5]; u=[[10,0],[0,10]]
 assert evsi(p,[[.5,.5],[.5,.5]],u)==pytest.approx(0)
 assert evsi(p,[[.9,.1],[.1,.9]],u)==pytest.approx(4)
def test_probabilities_validated():
 with pytest.raises(ValueError): evsi([.4,.4],[[1],[1]],[[1,0]])
 assert evsi([1,0],[[1,0],[0,1]],[[1,0]]) == pytest.approx(0)

