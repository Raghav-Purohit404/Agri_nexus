import numpy as np
import pytest
from lab_solution import affine_log_prob
def test_matches_affine_normal_density():
 x=np.array([1.,3.]); got=affine_log_prob(x,1.,2.)
 expected=-.5*np.array([0.,1.])**2-.5*np.log(2*np.pi)-np.log(2.)
 assert np.allclose(got,expected,atol=1e-12)
def test_invalid_scale_and_shape():
 with pytest.raises(ValueError): affine_log_prob(np.ones((2,1)),0,1)
 with pytest.raises(ValueError): affine_log_prob(np.ones(2),0,0)
