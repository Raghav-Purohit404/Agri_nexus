import numpy as np
import pytest
from lab_solution import coverage_by_mask
def test_coverage_per_mask():
 out=coverage_by_mask(np.array([0,2,4,5]),np.array([-1,0,0,6]),np.array([1,1,5,7]),np.array([0,0,.5,.5]));assert out=={0.:.5,.5:.5}
def test_invalid_bounds():
 with pytest.raises(ValueError): coverage_by_mask(np.array([1]),np.array([2]),np.array([0]),np.array([0]))
