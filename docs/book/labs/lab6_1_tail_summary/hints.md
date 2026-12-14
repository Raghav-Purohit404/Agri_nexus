Hint 1: Convert inputs to a finite one-dimensional NumPy array and reject empty input.
Hint 2: Use `np.quantile(..., method="linear")` for the five displayed quantiles.
Hint 3: Sort once; average the first `ceil((1-alpha)*N)` entries for lower-tail CVaR.
