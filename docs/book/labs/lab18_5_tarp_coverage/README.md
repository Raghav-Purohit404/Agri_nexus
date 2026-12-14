# Lab 18.5 — TARP-style ranks and coverage

**Goal and section:** evaluate posterior draws in §18 Posterior diagnostics. Estimated time: 90 minutes. Prerequisites: quantiles and Euclidean distance.

**Create:** `central_coverage(truth:(n,d), draws:(n,m,d), level:float=.9)->float` computes componentwise equal-tail interval coverage. `tarp_ranks(truth,draws,anchors:(n,d))->(n,)` computes the fraction of sample distances to each supplied anchor no greater than the truth distance. This is a compact distance-rank teaching analogue; use the full published TARP protocol for research.

**Steps:** (1) validate aligned finite arrays and level; (2) compute lower and upper sample quantiles by replicate and dimension; (3) average inclusion indicators; (4) compute Euclidean truth/anchor and draw/anchor distances; (5) form normalized empirical ranks; (6) repeat across simulated cases and report uncertainty.

**Run:** `python -m pytest -q docs/book/labs/lab18_5_tarp_coverage/test_lab.py`; expected under 1 s. Tests check a hand-constructed interval, bounded ranks, and invalid nominal level.

**Pitfalls:** mix batch and sample axes; report marginal as joint coverage; select anchors after seeing results; overinterpret few replicates. **Extensions:** bootstrap replicate-level coverage; compare calibrated and intentionally overconfident draws. **Link to HALO:** conceptual link to `farm_twin/halo/diagnostics.py` posterior diagnostic contracts; this simplified rank is not a claim that the stub implements TARP.
