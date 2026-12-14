1. The lower bound on every coefficient is part of the optimization problem.
2. `scipy.optimize.nnls(E, x)` solves the nonnegative least-squares objective.
3. Outline: validate; solve; reconstruct E@a; return a and its L2 residual.
