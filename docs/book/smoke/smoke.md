# Farm Twin — publishing pipeline smoke test

This file checks the book renderer before chapter drafting starts. A code listing, numbered equation, data table, vector figure, each callout style, and the full Lab 19.1 task are represented. The goal of this fixture is to catch layout and rendering failures, not to teach a chapter or make scientific claims.

## Equation rendering

$$\mathrm{Attention}(Q,K,V)=\operatorname{softmax}\left(\frac{QK^{\mathsf T}}{\sqrt{d_k}}\right)V$$

## Source listing

```python path=docs/book/labs/lab19_1_scaled_attention/starter.py lines=10-12
"""Student starter for Lab 19.1. Shapes are documented in README.md."""
from __future__ import annotations

import numpy as np


def scaled_dot_product_attention(query: np.ndarray, keys: np.ndarray, values: np.ndarray) -> np.ndarray:
    """Map query (d_k,), keys (n_keys,d_k), values (n_keys,d_v) to (d_v,)."""
    # TODO(step 1): validate shapes, finite values, and matching key dimensions.
    # TODO(step 2): compute and scale compatibility scores.
    # TODO(step 3): apply a numerically stable softmax and mix value rows.
    raise NotImplementedError("Complete Lab 19.1")
```

## Data table

| Quantity | Value | Meaning |
|---|---:|---|
| Keys | 2 | Candidate rows |
| Value width | 2 | Output dimension |

<figure class="figure"><svg viewBox="0 0 640 150" xmlns="http://www.w3.org/2000/svg"><rect x="12" y="45" width="150" height="60" rx="8" fill="#dce9e1" stroke="#285b4b"/><rect x="244" y="45" width="150" height="60" rx="8" fill="#e6edf0" stroke="#315e70"/><rect x="476" y="45" width="150" height="60" rx="8" fill="#f3e8d8" stroke="#8b6939"/><text x="87" y="80" text-anchor="middle" font-size="18">query + keys</text><text x="319" y="80" text-anchor="middle" font-size="18">stable weights</text><text x="551" y="80" text-anchor="middle" font-size="18">value mixture</text><path d="M165 75h73m-9-7 9 7-9 7M397 75h73m-9-7 9 7-9 7" fill="none" stroke="#384e45" stroke-width="3"/></svg><figcaption class="caption">Figure S1. The attention smoke-test data flow.</figcaption></figure>

<div class="smoke-callouts">
<div class="callout key"><h4>Key idea</h4><p>A styled callout must remain readable in greyscale print.</p></div>
<div class="callout intuition"><h4>Intuition</h4><p>Weights mix information from candidate rows.</p></div>
<div class="callout worked"><h4>Worked example</h4><p>Two scores produce normalized weights that sum to one.</p></div>
<div class="callout warning"><h4>Warning</h4><p>Subtract the maximum before exponentiation.</p></div>
<div class="callout status"><h4>Project status</h4><p>Coded, tested, integrated, validated are separate claims.</p></div>
<div class="callout alternatives"><h4>Alternatives</h4><p>Several inference and attention algorithms are compared in the chapters.</p></div>
<div class="callout critical"><h4>Critical flaw</h4><p>A successful rendering test does not validate a scientific model.</p></div>
<div class="callout lab"><h4>Build it yourself</h4><p>The associated complete student task is rendered on page three of the smoke proof.</p></div>
<div class="callout hint"><h4>Hint 1</h4><p>Find the score before normalizing.</p></div>
<div class="callout illustrative"><h4>Illustrative, not in the repo</h4><p>Use pseudocode when teaching future HALO internals.</p></div>
</div>

## Full sample lab

<div class="smoke-lab">
{{include:docs/book/labs/lab19_1_scaled_attention/README.md}}
</div>
