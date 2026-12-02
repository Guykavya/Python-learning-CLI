## Approach

The hit rate asks the question the product asks: "did the user find at least one thing they wanted on the page?" Excluding the seen items is part of the definition: recommending what the user already has would inflate every number. The cold slice answers a different question: how does the model treat the people it knows least?

## Code

```python
import numpy as np


def _hits(scores, seen, test_items, k, users):
    hits = []
    for u in users:
        s = np.where(seen[u], -np.inf, np.asarray(scores[u], dtype=float))
        top = np.argsort(-s, kind="stable")[:k]
        hits.append(bool(set(int(i) for i in top) & set(test_items[u])))
    return float(np.mean(hits)) if hits else 0.0


def hit_rate_at_k(scores, seen, test_items, k):
    users = [u for u, items in test_items.items() if len(items) > 0]
    return _hits(scores, seen, test_items, k, users)


def cold_hit_rate(scores, seen, test_items, k, max_train=3):
    users = [u for u, items in test_items.items() if len(items) > 0 and seen[u].sum() <= max_train]
    return _hits(scores, seen, test_items, k, users)
```

## Cost

`O(users · items log items)`; use `np.argpartition` for large catalogues.

## Another way

The chapter's cold-start experiment: with the 24 newest movies removed from training, **popularity, item-kNN and implicit ALS found none of their later 4+ ratings in the top 10** (they have no interactions to learn from), while a content-based genre profile found 21% (chance: 3%). Collaborative models cannot recommend what they have never seen interactions for; content features known on day one are what make cold items scoreable.
