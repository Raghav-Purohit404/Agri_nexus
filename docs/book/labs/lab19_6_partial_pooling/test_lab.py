import numpy as np
import pytest
from lab_solution import normal_normal_posterior
def test_closed_form_and_shrinkage():
 mu,var=normal_normal_posterior(0.,4.,np.array([10.,10.]),np.array([1.,100.]))
 assert np.allclose(mu,[8.,10/26]);assert np.allclose(var,[.8,100/26]);assert mu[0]>mu[1] and mu[1]<10
def test_invalid_variance():
 with pytest.raises(ValueError): normal_normal_posterior(0,0,[1],[1])
 with pytest.raises(ValueError): normal_normal_posterior(0,1,[1],[0])
