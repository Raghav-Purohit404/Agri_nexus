import numpy as np
import pytest
from lab_solution import born_probabilities
def test_born_rule():
 assert np.allclose(born_probabilities(np.array([1,1],complex)/np.sqrt(2)),[.5,.5]);assert np.array_equal(born_probabilities(np.array([0,1],complex)),[0,1])
def test_normalization_required():
 with pytest.raises(ValueError): born_probabilities(np.array([1,1],complex))
