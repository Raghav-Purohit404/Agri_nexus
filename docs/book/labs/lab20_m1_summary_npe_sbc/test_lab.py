import numpy as np
import pytest
import torch
from lab_solution import fit_npe,sbc_ranks

def test_neural_posterior_matches_conjugate_target():
    rng=np.random.default_rng(41); theta=rng.normal(size=4000); obs=theta+rng.normal(0,.5,size=4000)
    model=fit_npe(theta,obs,steps=300,seed=9)
    with torch.no_grad(): mu,var=model(torch.tensor([[1.]],dtype=torch.float32))
    assert abs(float(mu.item())-.8)<.06 and abs(float(var.item())-.2)<.06
    eval_rng=np.random.default_rng(808); truth=eval_rng.normal(size=300); x=truth+eval_rng.normal(0,.5,size=300)
    with torch.no_grad(): test_mu,test_var=model(torch.tensor(x,dtype=torch.float32).reshape(-1,1))
    draws=eval_rng.normal(test_mu.numpy(),np.sqrt(test_var.numpy()),size=(300,100)); ranks=sbc_ranks(truth,draws)
    counts=np.histogram(ranks,bins=np.linspace(0,100,6))[0]
    assert np.all((counts>25)&(counts<95))

def test_sbc_rank_shapes_and_invalid():
    truth=np.array([0.,2.]); draws=np.array([[-1.,1.,2.],[1.,3.,4.]])
    assert np.array_equal(sbc_ranks(truth,draws),[1,1])
    with pytest.raises(ValueError): sbc_ranks(truth,np.ones((3,2)))
