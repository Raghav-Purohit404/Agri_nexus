1. Each group gets a separate posterior update from the same normal prior.
2. Add precisions: posterior variance is `1 / (1/global_variance + sum(1/observation_variance))`.
3. Outline: for each sorted group, sum precision and precision-times-value, then normalize.
