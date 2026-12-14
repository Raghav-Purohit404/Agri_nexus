import numpy as np
import pytest
from lab_solution import pma
def test_fixed_output_and_order_invariance():
 rng=np.random.default_rng(8);x=rng.normal(size=(2,6,3));seeds=rng.normal(size=(2,3));mask=np.ones((2,6),bool);perm=[3,0,5,2,1,4]
 a=pma(x,seeds,mask);b=pma(x[:,perm],seeds,mask[:,perm]);assert a.shape==(2,2,3) and np.allclose(a,b,atol=1e-12)
 # Pooling must use the seed-query attention weights, not return a constant tensor.
 scores=np.einsum('sd,bnd->bsn',seeds,x)/np.sqrt(x.shape[-1]);weights=np.exp(scores-scores.max(axis=-1,keepdims=True));weights/=weights.sum(axis=-1,keepdims=True)
 assert np.allclose(a,weights@x,atol=1e-12) and np.linalg.norm(a)>0
def test_masked_token_has_no_effect():
 x=np.array([[[1.,0.],[0.,1.],[90.,90.]]]);s=np.array([[1.,1.]]);m=np.array([[1,1,0]],bool);a=pma(x,s,m);x[0,2]=[-50,-50];assert np.allclose(a,pma(x,s,m))
