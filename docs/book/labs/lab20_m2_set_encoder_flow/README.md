# Lab 20.M2 — Set encoder feeding a conditional affine flow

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

## Run on Windows PowerShell

Use the Python 3.11 core environment: `python -m pytest -q docs/book/labs/lab20_m2_set_encoder_flow/test_lab.py`. The private gate is `python tools/book_labs_check.py lab20_m2_set_encoder_flow`; expected runtime is under 2 seconds on CPU.

## What the tests check

The pooling test checks a hand-computed masked mean and invariance when rows are permuted. The flow test checks shape and finite log density. At location 1 and log scale 0, theta 2 has standard-normal log density at z=1, exactly `-0.5*(1+log(2*pi))`; this catches omission of the base density term. The empty-mask test rejects undefined pooling.

## Common pitfalls

Pooling padded values; dividing by padded length; using scale where log scale is expected; evaluating the forward transform instead of its inverse; omitting the log-Jacobian; treating this fixed affine family as a spline flow.

## Extensions and Link to HALO

Add multiple parameters with a diagonal affine flow, then compare against a spline density on a multimodal toy target. The conceptual target is `farm_twin/halo/encoder.py::SetEncoder.forward` feeding `farm_twin/halo/flows.py::SplineFlowHead.log_prob`; this exercise omits learned attention, coupling layers, context, and farm-data validation.
