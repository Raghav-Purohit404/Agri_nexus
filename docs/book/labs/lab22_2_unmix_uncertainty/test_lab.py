import numpy as np
import pytest
from lab_solution import bootstrap_abundance
def test_seeded_nonnegative_replicates():
 e=np.array([[1.,0.],[0.,1.],[1.,1.]]);x=e@np.array([.3,.7]);a=bootstrap_abundance(x,e,.05,100,44);assert a.shape==(100,2) and np.all(a>=0) and np.std(a[:,0])>0;assert np.array_equal(a,bootstrap_abundance(x,e,.05,100,44))
def test_invalid_sigma():
 with pytest.raises(ValueError): bootstrap_abundance(np.ones(2),np.eye(2),0,10,1)
