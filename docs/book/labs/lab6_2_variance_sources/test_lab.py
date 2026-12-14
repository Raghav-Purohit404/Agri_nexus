import numpy as np
import pytest
from lab_solution import decompose

def test_balanced_additive_sources_and_closure():
    weather=np.array([-3.,-1.,2.,2.])[:,None]
    parameter=np.array([-4.,1.,3.])[None,:]
    x=weather+parameter
    parts=decompose(x)
    assert parts["weather"] == pytest.approx(np.var(weather[:,0],ddof=0))
    assert parts["parameter"] == pytest.approx(np.var(parameter[0,:],ddof=0))
    assert parts["interaction_residual"] == pytest.approx(0.0,abs=1e-12)
    assert parts["weather"]+parts["parameter"]+parts["interaction_residual"] == pytest.approx(parts["total"])

def test_interaction_and_validation():
    x=np.array([[0.,1.],[1.,0.],[0.,1.]])
    p=decompose(x)
    assert p["interaction_residual"] >= 0
    assert sum(p[k] for k in ("weather","parameter","interaction_residual")) == pytest.approx(p["total"])
    with pytest.raises(ValueError): decompose(np.ones((1,3)))
    with pytest.raises(ValueError): decompose(np.array([[1.,np.nan],[2.,3.]]))
