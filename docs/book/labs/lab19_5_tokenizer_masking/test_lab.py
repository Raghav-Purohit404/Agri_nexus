import numpy as np
import pytest
from lab_solution import tokenize,masked_mean
def test_token_shape_and_mask_invariance():
 v=np.array([[2.,3.,100.]]);s=np.array([[.5,1.,4.]]);m=np.array([[0,1,0]]);t=np.array([[0.,.5,1.]]);p=np.array([[0,1,0]]);mask=np.array([[1,1,0]],bool);z=tokenize(v,s,m,t,p,mask,2,2);pooled=masked_mean(z,mask)
 assert z.shape==(1,3,7) and pooled.shape==(1,7);v[0,2]=-999;assert np.array_equal(pooled,masked_mean(tokenize(v,s,m,t,p,mask,2,2),mask))
def test_invalid_sigma_or_empty_mask():
 with pytest.raises(ValueError): tokenize([[1]],[[0]],[[0]],[[0]],[[0]],[[1]],1,1)
 with pytest.raises(ValueError): masked_mean(np.ones((1,2,3)),np.zeros((1,2),bool))
