# Lab 19.1 — Scaled dot-product attention

**Goal and learning:** implement the attention operation that maps a query and a set of key/value pairs into a weighted value. Estimated time: 60–90 minutes. Prerequisites: NumPy arrays, dot products, exponentials, and axis-aware reductions. Re-read Vol 2, Chapter 19, Section 19.2. You will write a numerically stable softmax and the (1/\sqrt{d_k}) scaling step; this toy lab does not import or reproduce HALO internals.

## Exact function to implement

In `lab_solution.py`, implement `scaled_dot_product_attention(query: np.ndarray, keys: np.ndarray, values: np.ndarray) -> np.ndarray`. `query` has shape `(d_k,)`, `keys` has shape `(n_keys, d_k)`, and `values` has shape `(n_keys, d_v)`; the function returns a float array of shape `(d_v,)`. Inputs must be finite, `n_keys` must be positive, and key dimension must match the query. The output is the convex weighted average of the value rows with weights proportional to `exp(query @ key / sqrt(d_k))`.

## Steps

1. Check the query is one-dimensional and the keys and values are two-dimensional.
2. Check the key count is positive and row counts and feature dimensions agree.
3. Compute each query/key dot product and divide by `sqrt(d_k)`.
4. Subtract the largest score before exponentiating so the softmax does not overflow.
5. Normalize the exponentials to weights that sum to one.
6. Multiply the weights by values and sum over the key axis.
7. Print the weights during development and confirm they are nonnegative and sum to one.

## Graded hints

**Hint 1:** attention first ranks keys by compatibility with the query, then uses those ranks to mix values.

**Hint 2:** if scores are (s_i), compute (w_i=\exp(s_i-\max_j s_j)/\sum_k\exp(s_k-\max_j s_j)).

**Hint 3 — illustrative pseudocode:**

```text
scores = keys @ query / sqrt(d_k)
scores -= max(scores)
weights = exp(scores) / sum(exp(scores))
return weights @ values
```

## Run the lab

From the repository root in the Python 3.11 environment, use `..venv311\Scripts\python.exe -m pytest docs/book/labs/lab19_1_scaled_attention/test_lab.py -q`. On a CPU the tests should complete in under one second. The starter is deliberately incomplete, so this direct command initially fails with `NotImplementedError`; after implementing the function it should pass all tests.

## What the tests check

The hand-computed two-key case checks the exact softmax weighting: with query `[1, 0]`, keys `[[1,0],[0,1]]`, and values `[[10,0],[0,10]]`, the scaled scores are `[1/√2, 0]` and the result is `[6.697615, 3.302385]` within absolute tolerance `1e-6`. This follows from weights `exp(1/√2)/(exp(1/√2)+1)` and `1/(exp(1/√2)+1)`. Shape tests check a different value width and reject mismatched rows, mismatched feature dimensions, empty keys, and non-finite values. An invariance test adds a constant to every score indirectly by adding a common key component aligned with the query; the normalized weights must remain unchanged within floating-point tolerance. A deliberately unscaled implementation fails the exact numerical check, making the test sensitive to the (1/\sqrt{d_k}) factor.

## Common pitfalls

Subtracting the maximum after exponentiation is too late to prevent overflow. Dividing by the number of keys is not softmax normalization. Scaling by `sqrt(n_keys)` instead of `sqrt(d_k)` changes attention with sequence length rather than feature width. Multiplying the weight vector along the value-feature axis gives the wrong shape; weights belong to the key-row axis. Returning weights instead of their weighted value sum changes the function contract.

## Extensions and link to HALO

Try a batch of queries, causal masking, and multiple heads whose outputs are concatenated. Then test permutation invariance when keys and values are permuted together. The conceptual HALO destination is the set encoder's attention operation; consult the exact current function signature through `tools/book_halo_sigs.py` rather than copying this toy signature. A real observation encoder must also handle padding masks, heterogeneous modalities, uncertainty and time features, and must be tested against the project’s observation contracts.
