import numpy as np
from lab_solution import in_range

def test_inclusive_bounds_and_multidimensional_rejection():
    lo=np.array([0.,10.]); hi=np.array([1.,20.])
    assert in_range(np.array([0.,20.]),lo,hi)
    assert in_range(np.array([.5,15.]),lo,hi)
    assert not in_range(np.array([1.01,15.]),lo,hi)
    assert not in_range(np.array([[.5,15.]]),lo,hi)
    assert not in_range(np.array([np.nan,15.]),lo,hi)

def test_shape_mismatch_is_false():
    assert not in_range(np.array([1.]),np.array([0.,0.]),np.array([2.,2.]))
