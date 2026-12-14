# Lab 9.1 — Strict emulator input-range guard

Implement `in_range(x, lower, upper)` in `starter.py`. It returns `True` only if the input, lower bounds, and upper bounds are finite one-dimensional arrays with identical shape and every input component lies inside inclusive bounds. Invalid dimensions, non-finite inputs, or mismatched shapes return `False`. Bounds must come from training data only; do not recompute them using calibration or test rows.

Run `python -m pytest docs/book/labs/lab9_1_range_guard/test_lab.py -q`, then `python tools/book_labs_check.py lab9_1_range_guard`.

Expected properties: inclusive endpoints pass; any out-of-range component fails; malformed/non-finite vectors fail closed. Tests cover endpoints and shapes. Common pitfall: checking only the mean distance or allowing NaNs through comparisons. Extension: return the indices and signed distances of out-of-range dimensions while preserving a strict boolean decision. This synthetic exercise does not run a farm emulator.
