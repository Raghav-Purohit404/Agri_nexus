import numpy as np
import pytest
from lab_solution import fair_crps
def test_hand_calculated_fair_crps():
 assert fair_crps(0.,np.array([-1.,1.]))==pytest.approx(0.)
 assert fair_crps(1.,np.array([1.,1.,1.]))==pytest.approx(0.)
def test_requires_two_finite_samples():
 with pytest.raises(ValueError): fair_crps(0.,np.array([0.]))
 with pytest.raises(ValueError): fair_crps(0.,np.array([0.,np.nan]))

