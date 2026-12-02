## Approach

Precision and recall count hits; NDCG also cares **where** they are: the discount `1 / log2(p + 2)` is 1 at the top and 0.63 at position 2. Dividing by the ideal DCG makes the metric comparable across users with different numbers of relevant items.

## Code

```python
import math


def dcg(hits):
    return sum(h / math.log2(p + 2) for p, h in enumerate(hits))


def user_metrics(rec, relevant, k):
    hits = [1 if item in relevant else 0 for item in list(rec)[:k]]
    n_rel = len(relevant)
    ideal = dcg([1] * min(n_rel, k))
    return {
        "precision": sum(hits) / k,
        "recall": sum(hits) / n_rel if n_rel else 0.0,
        "hit": float(sum(hits) > 0),
        "ndcg": dcg(hits) / ideal if ideal else 0.0,
    }
```

## Cost

`O(k)`.

## Another way

MAP@k averages the precision at each hit position; coverage and novelty (chapter section 9.2) describe the list as a whole instead of its accuracy. A metric must fit the product: precision@k for "is the page good", NDCG for "are the best items on top".
