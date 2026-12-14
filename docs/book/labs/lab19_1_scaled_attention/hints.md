# Graded hints for Lab 19.1

## Hint 1 — nudge

Treat each key row as a candidate explanation for the query. The dot product gives a compatibility score, but scores are not yet probabilities.

## Hint 2 — formula

Scale each score by the square root of the key feature count, then use a stable softmax: subtract the maximum score before taking exponentials. The final vector is the normalized score vector multiplied across the rows of `values`.

## Hint 3 — illustrative outline (not a solution)

```text
scores = keys @ query / sqrt(query.size)
scores = scores - scores.max()
weights = exp(scores)
weights = weights / weights.sum()
return weights @ values
```
