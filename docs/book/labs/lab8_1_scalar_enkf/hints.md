Hint 1: Center X and HX by their ensemble means; use denominator `N-1`.
Hint 2: `Pxy = A.T @ HA / (N-1)` and `Pyy = HA.T @ HA / (N-1) + R`.
Hint 3: Draw N observation perturbations with `rng.multivariate_normal(zeros, R, size=N)`.
