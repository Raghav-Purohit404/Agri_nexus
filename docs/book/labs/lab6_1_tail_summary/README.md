# Lab 6.1 — Summarize a lower-tail risk distribution

Implement `summarize` in `starter.py`. The samples are a finite empirical ensemble from a **toy, synthetic** scenario. Return `mean`, linear empirical quantiles `q05`, `q25`, `q50`, `q75`, `q95`, strict probability `p_below` (count of draws `< threshold` divided by N), and `cvar_lower`.

For CVaR, sort ascending and average the worst `ceil((1-alpha) * N)` values. This explicit finite-sample convention avoids ambiguity at tied quantiles. Require at least one finite input and `0 < alpha < 1`; do not mutate the caller's samples. The exercise tests numerical bookkeeping only and does not model farm risk.

Run: `python -m pytest docs/book/labs/lab6_1_tail_summary/test_lab.py -q` (fails until implemented), then `python tools/book_labs_check.py lab6_1_tail_summary`.

Expected properties: permutation invariance, p_below in [0,1], quantiles monotone, lower-tail CVaR no greater than the empirical mean for this alpha convention.

Tests explain exact quantiles, strict threshold behavior, finite-tail size, and invalid cases. Common pitfall: averaging every value below the interpolated quantile rather than exactly the prescribed tail count. Extensions: add an upper-tail CVaR and compare both tails. Keep sample values synthetic and out of the farm database.
