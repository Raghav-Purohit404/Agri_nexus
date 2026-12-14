import numpy as np
import pytest
from lab_solution import sample_prior_observations
def test_seeded_shapes_and_moments():
 a=sample_prior_observations(20000,np.random.default_rng(410)); b=sample_prior_observations(20000,np.random.default_rng(410)); assert all(x.shape==(20000,) for x in a); assert all(np.array_equal(x,y) for x,y in zip(a,b)); theta,y=a; assert abs(theta.mean())<.03 and abs(theta.var()-1)<.06 and abs(y.var()-1.25)<.06
def test_invalid_inputs():
 with pytest.raises(ValueError): sample_prior_observations(0,np.random.default_rng(1))
 with pytest.raises(ValueError): sample_prior_observations(3,np.random.default_rng(1),noise_sd=0)
