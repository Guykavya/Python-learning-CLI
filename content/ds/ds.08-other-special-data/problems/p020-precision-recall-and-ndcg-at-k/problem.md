# Precision, recall and NDCG at k

Chapter section 9.2. For a user the model returns a ranked list of items; the user's **relevant** items are known from the held-out data. With `hits[p] = 1` if the item at position `p` (0-based) of the first `k` is relevant:

- **precision@k** = `sum(hits) / k`: how much of the list is good (always divide by `k`, even if the list is shorter);
- **recall@k** = `sum(hits) / number of relevant items` (0 if there are none);
- **hit** = 1 if there is at least one hit, else 0;
- **DCG** = `Σ hits[p] / log2(p + 2)`: hits near the top count more; **NDCG@k** = DCG divided by the best possible DCG, the one of a list that starts with `min(n_relevant, k)` hits (0 if there are no relevant items).

Write:

1. `dcg(hits)` for a list of 0/1;
2. `user_metrics(rec, relevant, k)` for a ranked list `rec` and a set `relevant`, returning a dict with the keys `precision`, `recall`, `hit`, `ndcg` (floats). Only the first `k` items of `rec` are used.

## Example (the chapter's)

```text
rec = [A, X, B, Y, Z], relevant = {A, B, C}, k = 5
precision 2/5 = 0.4,  recall 2/3 = 0.6667,  hit 1.0
NDCG = (1/log2(2) + 1/log2(4)) / (1/log2(2) + 1/log2(3) + 1/log2(4)) = 1.5 / 2.1309 = 0.7039
```
