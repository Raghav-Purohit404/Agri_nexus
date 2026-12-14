import numpy as np
import pytest
from lab_solution import inject_discrepancy,typicality_score
def test_bias_scale_and_shift():
 t=np.array([0.,1.,2.]);x=np.array([1.,2.,3.]);assert np.allclose(inject_discrepancy(t,x,bias=1,multiplier=2),[3,5,7]);assert np.allclose(inject_discrepancy(t,x,timing_shift=1),[1,1,2])
def test_mahalanobis_and_singular():
 assert typicality_score(np.array([2.,3.]),np.zeros(2),np.eye(2))==13
 with pytest.raises(ValueError): typicality_score(np.array([1.]),np.zeros(1),np.zeros((1,1)))
