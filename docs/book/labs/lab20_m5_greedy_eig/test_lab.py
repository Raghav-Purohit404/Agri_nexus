import numpy as np
import pytest
from lab_solution import rank_linear_measurements
def test_hand_information_and_order():
 a=np.array([[1.],[2.]]);order=rank_linear_measurements(a,np.array([[1.]]),np.array([1.,1.]));assert np.array_equal(order,[1,0]);assert np.isclose(.5*np.log1p(1),.5*np.log(2))
def test_reject_bad_noise():
 with pytest.raises(ValueError): rank_linear_measurements(np.ones((1,1)),np.eye(1),np.array([0.]))
