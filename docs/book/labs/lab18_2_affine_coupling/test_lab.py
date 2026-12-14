import numpy as np
from lab_solution import coupling_forward,coupling_inverse
def test_round_trip_and_logdet_cancel():
 x=np.array([[1.,2.,3.],[-1.,0.,2.]]) ; mask=np.array([True,False,True]); shift=np.ones_like(x)*.3; scale=np.ones_like(x)*.2
 y,ld=coupling_forward(x,mask,shift,scale); xr=coupling_inverse(y,mask,shift,scale)
 assert np.allclose(x,xr,atol=1e-12)
 assert np.allclose(ld,[.2,.2])
 assert np.allclose(ld+np.sum(np.where(~mask[None,:],-scale,0),axis=1),0)
def test_fixed_partition_is_unchanged():
 x=np.arange(6.).reshape(2,3); mask=np.array([True,False,True]); y,_=coupling_forward(x,mask,np.ones_like(x),np.ones_like(x)*.1)
 assert np.array_equal(y[:,mask],x[:,mask])
