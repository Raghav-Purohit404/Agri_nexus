import numpy as np
import pytest
from lab_solution import sbc_ranks
def test_discrete_uniform_rank_histogram_from_exchangeable_draws():
 rng=np.random.default_rng(21);truth=rng.normal(size=(4000,1));draws=rng.normal(size=(4000,20,1));r=sbc_ranks(truth,draws)[:,0];hist=np.bincount(r,minlength=21);expected=len(r)/21
 assert np.all(np.abs(hist-expected)<6*np.sqrt(expected))
def test_ties_and_shape():
 assert sbc_ranks(np.array([[1.]]),np.array([[[0.],[1.],[2.]]])).item()==1
 with pytest.raises(ValueError): sbc_ranks(np.ones((2,1)),np.ones((1,2,1)))
