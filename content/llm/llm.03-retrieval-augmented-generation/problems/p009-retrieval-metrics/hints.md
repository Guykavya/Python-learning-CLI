## Hint 1

`recall_at_k`: look at `ranking[:k]`. `reciprocal_rank`: `enumerate(ranking, start=1)`. `ndcg_at_k`: two sums with `1 / log2(i + 2)`; for the ideal, how many relevant items can fit in the first `k` places?

## Hint 2

```text
dcg = sum(1/log2(i+2) for i, r in enumerate(ranking[:k]) if r in relevant)
ideal = sum(1/log2(i+2) for i in range(min(len(relevant), k)));  return dcg / ideal if ideal else 0.0
```
