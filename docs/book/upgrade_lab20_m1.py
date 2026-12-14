"""Make Lab 20.M1 a real, CPU-only fixed-summary neural posterior exercise."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LAB = ROOT / "docs/book/labs/lab20_m1_summary_npe_sbc"
PRIVATE = ROOT / "docs/book/labs/_reference"

STARTER = '''import numpy as np
import torch

class ConditionalGaussian(torch.nn.Module):
    """Linear neural posterior q(theta|x); input and output batches have shape (n,1)."""
    def __init__(self) -> None:
        super().__init__()
        raise NotImplementedError

    def forward(self, observation: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        """Return conditional mean and positive variance, each shape (n,1)."""
        raise NotImplementedError

def fit_npe(theta: np.ndarray, observation: np.ndarray, steps: int = 300, seed: int = 7) -> ConditionalGaussian:
    """Fit the conditional Gaussian log score using fixed scalar summary x."""
    raise NotImplementedError

def sbc_ranks(truth: np.ndarray, draws: np.ndarray) -> np.ndarray:
    """Return tie-free ranks for truth (n,) against draws (n,m)."""
    raise NotImplementedError
'''

REFERENCE = '''import numpy as np
import torch

class ConditionalGaussian(torch.nn.Module):
    def __init__(self):
        super().__init__(); self.mean_layer=torch.nn.Linear(1,1); self.log_variance=torch.nn.Parameter(torch.tensor(0.0))
    def forward(self,observation):
        mean=self.mean_layer(observation); variance=self.log_variance.exp().expand_as(mean)
        return mean,variance

def fit_npe(theta,observation,steps=300,seed=7):
    y=np.asarray(theta,dtype=np.float32).reshape(-1,1); x=np.asarray(observation,dtype=np.float32).reshape(-1,1)
    if y.shape!=x.shape or len(y)<8 or steps<1 or not np.isfinite(y).all() or not np.isfinite(x).all(): raise ValueError("invalid training data")
    with torch.random.fork_rng(devices=[]):
        torch.manual_seed(seed); model=ConditionalGaussian(); tx=torch.from_numpy(x); ty=torch.from_numpy(y); opt=torch.optim.Adam(model.parameters(),lr=.025)
        for _ in range(steps):
            mu,var=model(tx); loss=.5*(torch.log(var)+(ty-mu).square()/var).mean(); opt.zero_grad(); loss.backward(); opt.step()
    return model.eval()

def sbc_ranks(truth,draws):
    t=np.asarray(truth,float);d=np.asarray(draws,float)
    if t.ndim!=1 or d.ndim!=2 or d.shape[0]!=len(t) or d.shape[1]<1 or not np.isfinite(t).all() or not np.isfinite(d).all(): raise ValueError("invalid SBC arrays")
    return np.sum(d<t[:,None],axis=1)
'''

TEST = '''import numpy as np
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
'''

MUTANT = '''import numpy as np
import torch
class ConditionalGaussian(torch.nn.Module):
    def __init__(self):
        super().__init__(); self.mean_layer=torch.nn.Linear(1,1); self.log_variance=torch.nn.Parameter(torch.tensor(0.0))
    def forward(self,observation):
        return self.mean_layer(observation),self.log_variance.exp().expand_as(observation)
def fit_npe(theta,observation,steps=300,seed=7):
    return ConditionalGaussian().eval()
def sbc_ranks(truth,draws):
    return np.zeros(len(truth),dtype=int)
'''

README = '''# Lab 20.M1 — Fixed-summary neural posterior estimator and SBC

**Goal and learning:** train the smallest conditional neural density estimator that can be checked against a known posterior, then compute simulation-based calibration ranks. Estimated time: 2–3 hours. Prerequisites: Gaussian log density, PyTorch tensors, and conditional probability. Re-read Chapter 20, M1 and Chapter 18, posterior diagnostics. This is a one-dimensional synthetic case; it is not a farm posterior or a HALO implementation.

## What to create

In `lab_solution.py`, implement `ConditionalGaussian(torch.nn.Module)`, `fit_npe(theta: np.ndarray, observation: np.ndarray, steps: int = 300, seed: int = 7) -> ConditionalGaussian`, and `sbc_ranks(truth: np.ndarray, draws: np.ndarray) -> np.ndarray`. Training inputs are aligned float vectors `(n,)`, with the observation serving as a fixed-size scalar summary. The module accepts tensors `(batch,1)` and returns mean and variance `(batch,1)`. SBC accepts truth `(n,)` and posterior draws `(n,m)` and returns ranks in `[0,m]`.

## Steps

1. Define a linear mean layer and a learned scalar log variance; exponentiate the latter to keep variance positive.
2. Validate finite aligned arrays and a positive training-step count.
3. Create the network under an isolated Torch RNG context with the supplied seed.
4. Optimize the conditional Gaussian negative log score `0.5 * (log(var) + (theta - mean)^2 / var)` on synthetic prior-predictive pairs.
5. Return the fitted model in evaluation mode.
6. Compute ranks by counting posterior draws strictly below each truth; reject shape mismatches and non-finite values.
7. Compare predictions at observation 1 against the exact conjugate posterior for prior variance 1 and noise variance 0.25: mean 0.8, variance 0.2.

## Graded hints

Hint 1: the estimator is a conditional density, so train on paired `(observation, theta)` draws.

Hint 2: maximize Gaussian log density, equivalently minimize `0.5 * (log(var) + residual**2 / var)`.

Hint 3 — ILLUSTRATIVE outline, not a solution:

```text
with isolated_seed(seed):
    model = ConditionalGaussian()
    for step in range(steps):
        mean, variance = model(x)
        loss = gaussian_nll(theta, mean, variance)
        update(model, loss)
```

## Run on Windows PowerShell

Use the isolated CPU Torch lab environment from Appendix H: `.book-labs/torch311/Scripts/python.exe -m pytest -q docs/book/labs/lab20_m1_summary_npe_sbc/test_lab.py`. The private checker command is `python tools/book_labs_check.py --python .book-labs/torch311/Scripts/python.exe lab20_m1_summary_npe_sbc`. Expected runtime is under 20 seconds on CPU. The project core does not depend on Torch for this lab.

## What the tests check

The fitted conditional mean and variance at `x=1` are within 0.06 of analytic values 0.8 and 0.2; this tolerance accounts for finite training steps and float32 optimization. A held-out prior-predictive SBC run uses seed 808, 300 independent cases, 100 posterior draws, and five rank bins; each bin must contain 25–95 cases. This broad range catches severe miscalibration without claiming a general calibration guarantee. A hand-computed rank test and shape rejection protect the rank helper.

## Common pitfalls

Using the global Torch seed outside an isolated RNG context; predicting variance instead of log variance; omitting the variance term in the log score; training on generated pairs that do not follow the stated simulator; confusing tie handling with random jitter; interpreting the one-dimensional conjugate case as a field result.

## Extensions and Link to HALO

Add a nonlinear simulator and compare a small hidden layer with the linear model using held-out simulations. Plot SBC rank counts over many independent prior-predictive cases and add replicate uncertainty. The related HALO contracts are `farm_twin/halo/poc_baseline.py::run_poc_baseline` and `farm_twin/halo/diagnostics.py::compute_sbc_ranks`; this exercise uses a simple conditional Gaussian, not HALO's proposed inference architecture.
'''

HINTS = "Hint 1: train on paired simulator draws.\nHint 2: use the conditional Gaussian negative log score.\nHint 3: `model(x) -> mean, variance`; minimize the stated score (outline only).\n"


def apply() -> None:
    for path, content in ((LAB / "starter.py", STARTER), (LAB / "test_lab.py", TEST), (LAB / "README.md", README), (LAB / "hints.md", HINTS), (PRIVATE / "lab20_m1_summary_npe_sbc.py", REFERENCE), (PRIVATE / "lab20_m1_summary_npe_sbc_wrong.py", MUTANT)):
        path.write_text(content, encoding="utf-8")


if __name__ == "__main__":
    apply()
    print("Updated M1 to a Torch CPU conditional neural posterior exercise")
