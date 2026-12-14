import torch
import pytest
from lab_solution import multihead_self_attention,masked_mean_pool
def test_equivariance_and_invariant_pool():
 torch.manual_seed(7);x=torch.randn(2,5,4);ws=[torch.eye(4) for _ in range(4)];mask=torch.tensor([[1,1,1,0,0],[1,1,1,1,1]],dtype=torch.bool);perm=torch.tensor([3,0,4,1,2])
 y=multihead_self_attention(x,*ws,2);yp=multihead_self_attention(x[:,perm],*ws,2)
 torch.testing.assert_close(yp,y[:,perm]);torch.testing.assert_close(masked_mean_pool(y,mask),masked_mean_pool(yp,mask[:,perm]))
def test_bad_heads_and_empty_mask():
 with pytest.raises(ValueError): multihead_self_attention(torch.ones(1,2,3),*[torch.eye(3)]*4,2)
 with pytest.raises(ValueError): masked_mean_pool(torch.ones(1,2,3),torch.zeros(1,2,dtype=torch.bool))
