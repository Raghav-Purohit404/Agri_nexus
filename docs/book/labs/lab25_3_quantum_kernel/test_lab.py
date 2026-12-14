import numpy as np
import pytest
from lab_solution import rbf_gram
def test_gram_properties():
 k=rbf_gram(np.array([[0.],[1.],[2.]]),.5);assert np.allclose(k,k.T) and np.allclose(np.diag(k),1) and np.linalg.eigvalsh(k).min()>-1e-10
def test_invalid_gamma():
 with pytest.raises(ValueError): rbf_gram(np.ones((2,1)),0)
