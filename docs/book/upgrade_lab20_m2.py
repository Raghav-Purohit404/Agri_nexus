"""Upgrade M2 to a mask-aware set encoder plus a conditional affine flow."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LAB = ROOT / "docs/book/labs/lab20_m2_set_encoder_flow"
PRIVATE = ROOT / "docs/book/labs/_reference"

STARTER = '''import numpy as np
def masked_mean(tokens: np.ndarray, mask: np.ndarray) -> np.ndarray:
    """Pool valid (B,N,D) tokens to (B,D), rejecting empty sets."""
    raise NotImplementedError
def conditional_flow_parameters(summary: np.ndarray, mean_weights: np.ndarray, log_scale_weights: np.ndarray, log_scale_bias: float) -> tuple[np.ndarray, np.ndarray]:
    """Map summaries (B,D) to scalar affine-flow location and log scale (B,)."""
    raise NotImplementedError
def conditional_flow_log_prob(theta: np.ndarray, location: np.ndarray, log_scale: np.ndarray) -> np.ndarray:
    """Evaluate log q(theta|summary) for theta, location and log_scale of shape (B,)."""
    raise NotImplementedError
'''

REFERENCE = '''import numpy as np
def masked_mean(tokens,mask):
    x=np.asarray(tokens,float);m=np.asarray(mask,bool)
    if x.ndim!=3 or m.shape!=x.shape[:2] or not np.isfinite(x).all() or (m.sum(1)==0).any(): raise ValueError("invalid or empty set")
    return (x*m[...,None]).sum(1)/m.sum(1,keepdims=True)
def conditional_flow_parameters(summary,mean_weights,log_scale_weights,log_scale_bias):
    x=np.asarray(summary,float);wm=np.asarray(mean_weights,float);ws=np.asarray(log_scale_weights,float)
    if x.ndim!=2 or wm.shape!=(x.shape[1],) or ws.shape!=wm.shape or not np.isfinite(x).all() or not np.isfinite(wm).all() or not np.isfinite(ws).all() or not np.isfinite(log_scale_bias): raise ValueError("invalid flow parameters")
    return x@wm,x@ws+log_scale_bias
def conditional_flow_log_prob(theta,location,log_scale):
    t=np.asarray(theta,float);m=np.asarray(location,float);s=np.asarray(log_scale,float)
    if t.ndim!=1 or m.shape!=t.shape or s.shape!=t.shape or not np.isfinite(t).all() or not np.isfinite(m).all() or not np.isfinite(s).all(): raise ValueError("invalid density arrays")
    z=(t-m)*np.exp(-s);return -.5*(z*z+np.log(2*np.pi))-s
'''

TEST = '''import numpy as np
import pytest
from lab_solution import masked_mean,conditional_flow_parameters,conditional_flow_log_prob
def test_masked_set_to_flow_and_permutation():
    x=np.array([[[1.,3.],[3.,5.],[999.,999.]]]);mask=np.array([[1,1,0]],bool);z=masked_mean(x,mask);assert np.allclose(z,[[2.,4.]])
    mu,ls=conditional_flow_parameters(z,np.array([.5,-.25]),np.array([.1,.2]),-.3);lp=conditional_flow_log_prob(np.array([1.]),mu,ls);assert mu.shape==ls.shape==lp.shape==(1,) and np.isfinite(lp).all()
    p=[2,0,1];assert np.allclose(z,masked_mean(x[:,p],mask[:,p]))
def test_change_of_variables_and_empty_mask():
    assert np.isclose(conditional_flow_log_prob(np.array([2.]),np.array([1.]),np.array([0.])), -.5*(1+np.log(2*np.pi)))
    with pytest.raises(ValueError): masked_mean(np.ones((1,2,3)),np.zeros((1,2),bool))
'''

MUTANT = '''import numpy as np
def masked_mean(tokens,mask): return np.asarray(tokens).mean(1)
def conditional_flow_parameters(summary,mean_weights,log_scale_weights,log_scale_bias):
    x=np.asarray(summary);return x@np.asarray(mean_weights),x@np.asarray(log_scale_weights)+log_scale_bias
def conditional_flow_log_prob(theta,location,log_scale):
    z=(np.asarray(theta)-location)*np.exp(-np.asarray(log_scale));return -.5*(z*z+np.log(2*np.pi))
'''

README = '''# Lab 20.M2 — Set encoder feeding a conditional affine flow

**Goal and learning:** pool a variable-sized masked observation set, condition an invertible density on the pooled summary, and evaluate its normalized log density. Estimated time: 2 hours. Prerequisites: matrix multiplication, boolean masks, and the change-of-variables result in Chapter 18. Re-read Chapter 19, masking and pooling. This is a NumPy toy; no HALO neural encoder is implemented.

## What to create

Implement in `lab_solution.py`: `masked_mean(tokens: np.ndarray, mask: np.ndarray) -> np.ndarray`, with tokens `(B,N,D)`, mask `(B,N)` and output `(B,D)`; `conditional_flow_parameters(summary: np.ndarray, mean_weights: np.ndarray, log_scale_weights: np.ndarray, log_scale_bias: float) -> tuple[np.ndarray, np.ndarray]`, with summary `(B,D)` and vector weights `(D,)`, returning location and log scale `(B,)`; and `conditional_flow_log_prob(theta: np.ndarray, location: np.ndarray, log_scale: np.ndarray) -> np.ndarray`, with all inputs `(B,)` and output `(B,)`.

The conditional flow is `theta = location(summary) + exp(log_scale(summary))*z` for `z~N(0,1)`. Therefore `log q(theta|summary) = log phi((theta-location)/exp(log_scale)) - log_scale`.

## Steps

1. Validate tensor ranks, matching mask dimensions, and nonempty valid observations.
2. Compute a masked sum divided by the valid count for each batch row.
3. Map the summary to location and log scale using the supplied weight vectors.
4. Standardize theta using the inverse affine transform.
5. Evaluate standard-normal log density and subtract the log absolute Jacobian.
6. Check permutation invariance and compare a zero-log-scale case with the standard normal log density.

## Graded hints

Hint 1: the pooling stage must ignore padded tokens before the flow is conditioned.

Hint 2: the inverse standardized value is `(theta-location)*exp(-log_scale)` and the log determinant is `log_scale`.

Hint 3 — ILLUSTRATIVE outline:

```text
summary = masked_sum / valid_count
location = summary @ mean_weights
log_scale = summary @ scale_weights + bias
z = (theta-location) * exp(-log_scale)
log_q = standard_normal_logpdf(z) - log_scale
```

## Run on Windows PowerShell

Use the Python 3.11 core environment: `python -m pytest -q docs/book/labs/lab20_m2_set_encoder_flow/test_lab.py`. The private gate is `python tools/book_labs_check.py lab20_m2_set_encoder_flow`; expected runtime is under 2 seconds on CPU.

## What the tests check

The pooling test checks a hand-computed masked mean and invariance when rows are permuted. The flow test checks shape and finite log density. At location 1 and log scale 0, theta 2 has standard-normal log density at z=1, exactly `-0.5*(1+log(2*pi))`; this catches omission of the base density term. The empty-mask test rejects undefined pooling.

## Common pitfalls

Pooling padded values; dividing by padded length; using scale where log scale is expected; evaluating the forward transform instead of its inverse; omitting the log-Jacobian; treating this fixed affine family as a spline flow.

## Extensions and Link to HALO

Add multiple parameters with a diagonal affine flow, then compare against a spline density on a multimodal toy target. The conceptual target is `farm_twin/halo/encoder.py::SetEncoder.forward` feeding `farm_twin/halo/flows.py::SplineFlowHead.log_prob`; this exercise omits learned attention, coupling layers, context, and farm-data validation.
'''

HINTS = "Hint 1: pool valid observations before conditioning.\nHint 2: inverse affine flow uses exp(-log_scale); subtract log_scale from log density.\nHint 3: mask pool; summarize; condition; invert; evaluate base density (outline only).\n"

def apply() -> None:
    for p, s in ((LAB/"starter.py",STARTER),(LAB/"test_lab.py",TEST),(LAB/"README.md",README),(LAB/"hints.md",HINTS),(PRIVATE/"lab20_m2_set_encoder_flow.py",REFERENCE),(PRIVATE/"lab20_m2_set_encoder_flow_wrong.py",MUTANT)):
        p.write_text(s,encoding="utf-8")

if __name__ == "__main__":
    apply()
    print("Updated M2 to a mask-aware conditional affine flow exercise")
