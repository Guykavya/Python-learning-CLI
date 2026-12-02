## Approach

Popularity is the same list for everybody, minus what each user has already rated. A stable sort gives the tie rule for free, because the items enter in id order.

## Code

```python
import numpy as np


class Popularity:
    def fit(self, train, n_users, n_items):
        self.count_ = np.bincount(train["item"].to_numpy(), minlength=n_items)
        self.seen_ = np.zeros((n_users, n_items), dtype=bool)
        self.seen_[train["user"].to_numpy(), train["item"].to_numpy()] = True
        return self

    def recommend(self, users, k):
        out = []
        order = np.argsort(-self.count_, kind="stable")                 # most rated first, ties: smaller item id first
        for u in np.asarray(users):
            candidates = order[~self.seen_[u][order]]
            out.append(candidates[:k])
        return np.array(out, dtype=int)
```

## Cost

One sort at fit; `O(items)` per user.

## Another way

In the chapter's data popularity scores NDCG@10 0.056 against 0.022 for random: **people really do watch what is popular**, so every personalised model must beat it (and show the interval). The price: the same list for everyone, 17% of the catalogue ever recommended, an exposure Gini of 0.95.
