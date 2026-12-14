# Lab 6.2 — Attribute variance to weather and parameters

Implement `decompose(values)`. Input is a finite balanced matrix whose rows are weather draws and columns are parameter draws. Use a two-way balanced ANOVA partition: total sum of squares about the grand mean, weather sum of squares from row means, parameter sum of squares from column means, and the remaining interaction/error sum of squares. Convert each sum-of-squares fraction to a component of the population variance (`ddof=0`) and return keys `weather`, `parameter`, `interaction_residual`, and `total`.

Require at least two rows and two columns and finite values. Do not silently clip negative residuals: with the exact balanced sum-of-squares partition the residual is nonnegative apart from floating-point roundoff. A tiny negative residual may be set to zero only within a documented numerical tolerance, with closure preserved. These toy values are synthetic and make no statement about actual farm uncertainty.

Run: `python -m pytest docs/book/labs/lab6_2_variance_sources/test_lab.py -q`, then `python tools/book_labs_check.py lab6_2_variance_sources`.

Expected properties: component sum closes to total; adding a constant to every cell leaves all variances unchanged; scaling by c scales each variance by c²; additive matrices have negligible interaction residual. Tests cover the balanced decomposition and invalid shape/non-finite values. Common pitfall: independently computing marginal variances and adding them without a balanced ANOVA partition. Extension: add a reproducible bootstrap interval for each variance component.
