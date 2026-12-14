import numpy as np
import pytest
from lab_solution import masked_mean,conditional_flow_parameters,conditional_flow_log_prob
def test_masked_set_to_flow_and_permutation():
    x=np.array([[[1.,3.],[3.,5.],[999.,999.]]]);mask=np.array([[1,1,0]],bool);z=masked_mean(x,mask);assert np.allclose(z,[[2.,4.]])
    mu,ls=conditional_flow_parameters(z,np.array([.5,-.25]),np.array([.1,.2]),-.3);lp=conditional_flow_log_prob(np.array([1.]),mu,ls);assert mu.shape==ls.shape==lp.shape==(1,) and np.isfinite(lp).all()
    p=[2,0,1];assert np.allclose(z,masked_mean(x[:,p],mask[:,p]))
def test_change_of_variables_and_empty_mask():
    assert np.isclose(conditional_flow_log_prob(np.array([2.]),np.array([1.]),np.array([0.])), -.5*(1+np.log(2*np.pi)))
    with pytest.raises(ValueError): masked_mean(np.ones((1,2,3)),np.zeros((1,2),bool))
