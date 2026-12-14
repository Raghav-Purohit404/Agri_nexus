import numpy as np
import pytest
from lab_solution import sample_product_mps
def test_shape_seed_and_frequency():
 p=np.array([.2,.7]);a=sample_product_mps(p,10000,np.random.default_rng(31));b=sample_product_mps(p,10000,np.random.default_rng(31));assert a.shape==(10000,2) and np.array_equal(a,b) and set(np.unique(a))<={0,1} and np.allclose(a.mean(0),p,atol=.02)
def test_invalid_probabilities():
 with pytest.raises(ValueError): sample_product_mps(np.array([1.2]),4,np.random.default_rng(1))
