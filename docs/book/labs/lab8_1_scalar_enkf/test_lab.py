import numpy as np
import pytest
from lab_solution import analysis_step

def test_explicit_rng_reproducibility_and_update():
    X=np.array([[1.],[2.],[3.],[4.]])
    y=np.array([5.]); H=np.array([[1.]]); R=np.array([[.5]])
    a=analysis_step(X,y,H,R,np.random.default_rng(12))
    b=analysis_step(X,y,H,R,np.random.default_rng(12))
    assert a.shape==X.shape and np.isfinite(a).all()
    assert np.array_equal(a,b)
    assert abs(a.mean()-5.) < abs(X.mean()-5.)

def test_bad_shapes_rejected():
    with pytest.raises(ValueError): analysis_step(np.ones((3,2)),np.array([1.]),np.ones((1,1)),np.eye(1),np.random.default_rng(1))
