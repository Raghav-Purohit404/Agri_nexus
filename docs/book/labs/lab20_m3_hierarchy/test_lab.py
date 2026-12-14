import numpy as np
import pytest
from lab_solution import pool_group_means
def test_closed_form_and_group_separation():
 labels,m,v=pool_group_means([10,10],[1,100],['a','b'],0,4);assert list(labels)==['a','b'];assert np.allclose(m,[8,10/26]);assert np.allclose(v,[.8,100/26])
def test_invalid_variance():
 with pytest.raises(ValueError): pool_group_means([1],[0],['a'],0,1)
