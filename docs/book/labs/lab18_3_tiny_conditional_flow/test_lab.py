import numpy as np
import pytest
from lab_solution import fit_conditional_flow,sample_conditional_flow
def test_fit_toy_linear_context_and_seeded_samples():
 rng=np.random.default_rng(12);x=rng.normal(size=(400,1));y=np.column_stack([1+2*x[:,0],-1+.5*x[:,0]])+rng.normal(scale=.03,size=(400,2))
 coef,scale=fit_conditional_flow(x,y);assert np.allclose(coef[1],[2,.5],atol=.02);assert np.all(scale>0)
 a=sample_conditional_flow([.25],coef,scale,200,np.random.default_rng(4));b=sample_conditional_flow([.25],coef,scale,200,np.random.default_rng(4))
 assert a.shape==(200,2) and np.array_equal(a,b);assert np.allclose(a.mean(axis=0),[1.5,-.875],atol=.03)
def test_invalid_sample_count():
 with pytest.raises(ValueError): sample_conditional_flow([0],np.ones((2,1)),np.ones(1),0,np.random.default_rng(1))
