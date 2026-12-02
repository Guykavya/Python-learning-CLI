## Hint 1

For one user, mask the seen items with `-inf` before ranking, so they can never enter the top-`k`. A stable `argsort` of the **negated** scores keeps the smaller item id first on ties. What makes a user a "hit"?

## Hint 2

```text
for each user with held-out items (and, for cold_hit_rate, seen[u].sum() <= max_train):
    s = where(seen[u], -inf, scores[u]);  top = argsort(-s, kind="stable")[:k]
    hit = any held-out item in top
return mean of the hits (0.0 if there are no users)
```
