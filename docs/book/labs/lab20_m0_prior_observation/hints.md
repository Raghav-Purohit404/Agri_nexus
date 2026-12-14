1. Use the caller-owned generator for both independent draws.
2. `y = theta + rng.normal(0, noise_sd, size=n)`.
3. Outline: validate; draw theta; draw epsilon; return theta, theta + epsilon.
