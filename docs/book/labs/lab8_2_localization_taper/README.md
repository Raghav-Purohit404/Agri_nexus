# Lab 8.2 — Compact covariance localization taper

Implement the Gaspari–Cohn fifth-order compactly supported correlation taper in `starter.py`. Let `r = abs(distance)/cutoff_radius`; use the two polynomial branches for `0 <= r <= 1` and `1 < r < 2`, and return zero for `r >= 2`. The function is symmetric and equals one at zero distance. The project helper's documented convention returns one when cutoff radius is non-positive; preserve that explicit contract.

Run `python -m pytest docs/book/labs/lab8_2_localization_taper/test_lab.py -q`, then `python tools/book_labs_check.py lab8_2_localization_taper`.

Expected properties: symmetry, compact support, known values at r=0,1,2, and outputs in [0,1] on the tested interval. Tests tie the midpoint to the polynomial value 5/24. Pitfall: applying the second branch at r=1 or forgetting the absolute distance. Extension: plot the taper and explain how a cutoff radius changes the localization footprint. This is a numerical helper exercise only, not an assimilation of measured farm data.
