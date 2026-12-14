import numpy as np
import pytest
from lab_solution import unmix_nonnegative
def test_exact_mixture_and_residual():
 e=np.array([[1.,0.],[0.,1.],[1.,1.]]);truth=np.array([.25,.75]);a,r=unmix_nonnegative(e@truth,e);assert np.allclose(a,truth,atol=1e-10) and r<1e-10 and np.all(a>=0);a,_=unmix_nonnegative(np.array([.1,1.]),np.array([[1.,1.],[0.,1.]]));assert np.all(a>=0)
def test_invalid_shapes():
 with pytest.raises(ValueError): unmix_nonnegative(np.ones(2),np.ones((3,1)))
