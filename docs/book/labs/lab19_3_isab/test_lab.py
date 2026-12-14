import numpy as np
import pytest
from lab_solution import isab
def test_shape_and_permutation_equivariance():
 rng=np.random.default_rng(3);x=rng.normal(size=(2,7,4));ind=rng.normal(size=(3,4));perm=[4,0,2,6,1,3,5];y=isab(x,ind);yp=isab(x[:,perm],ind)
 assert y.shape==x.shape and np.allclose(yp,y[:,perm],atol=1e-12)
def test_invalid_inducing_shape():
 with pytest.raises(ValueError): isab(np.ones((1,2,3)),np.ones((2,4)))
