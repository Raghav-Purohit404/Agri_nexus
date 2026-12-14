import numpy as np
import pytest
from lab_solution import finite_eig
def test_dependence_and_independence():
 x=np.tile([0,1],100);assert finite_eig(x,x)>.5;assert finite_eig(x,np.repeat([0,1],100))<.02
def test_invalid_pairs():
 with pytest.raises(ValueError): finite_eig(np.array([1]),np.array([1]))
