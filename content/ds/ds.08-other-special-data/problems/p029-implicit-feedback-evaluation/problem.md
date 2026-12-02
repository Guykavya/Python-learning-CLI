# Implicit feedback evaluation

Chapter sections 13.1 and 13.2. With **implicit** feedback (views, clicks, purchases) there are no ratings, only a yes/no matrix of what happened, and the held-out data are items the user later interacted with. The metric is the **hit rate**: the share of users for whom at least one held-out item appears in
their top-`k`. Cold-start users (those with very little history) are judged separately.

Write two functions. In both, `scores` is a dense array `n_users × n_items`, `seen` a boolean array of the same shape (the training interactions) and `test_items` a dict `{user: set of held-out items}`.

1. `hit_rate_at_k(scores, seen, test_items, k)`: for every user in `test_items` whose set is **not empty**, take the `k` items with the highest score **among the items not in `seen[user]`** (ties broken in favour of the **smaller item id**); the user is a **hit** if one of the held-out items is among them. Return the mean over those users as a float; `0.0` if there is no such user.
2. `cold_hit_rate(scores, seen, test_items, k, max_train=3)`: the same, but only over the users with **at most `max_train`** training interactions (`seen[user].sum() <= max_train`).

## Example

```text
seen:   user 0 saw items {0, 1}; user 1 none; user 2 saw {0}; user 3 saw {0, 1, 2, 3}      (6 items)
scores: every user has [0.9, 0.8, 0.7, 0.6, 0.5, 0.4]          test_items = {0: {2}, 1: {5}, 2: {1}, 3: {4}},  k = 2
user 0: top-2 unseen = [2, 3] -> hit;   user 1: [0, 1] -> miss;   user 2: [1, 2] -> hit;   user 3: [4, 5] -> hit
hit_rate_at_k = 3/4 = 0.75;   cold_hit_rate (users with <= 3 seen: 0, 1, 2) = 2/3
```
