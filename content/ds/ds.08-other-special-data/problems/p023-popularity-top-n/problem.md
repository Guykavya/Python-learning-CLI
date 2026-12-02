# Popularity top-N

Chapter section 10.1. The strongest non-personalised recommender is "what everyone watches": rank the items by the **number of ratings** in the training data. It must never recommend what the user has already rated.

Write the class `Popularity` with:

- `fit(train, n_users, n_items)`: `train` is a DataFrame with the columns `user, item, rating`; the number of training ratings of every item goes to `count_` (an array of length `n_items`); remember which items every user has rated (a boolean `seen_` matrix `n_users × n_items`). Return `self`.
- `recommend(users, k)`: for every user in `users` (an array of user ids) the **`k` items with the highest count among the items the user has not rated**, best first. Ties in the count are broken in favour of the **smaller item id**. Return an integer array of shape `(len(users), k)`. (Assume every user has at least `k` unrated items.)

## Example

```text
user 0 rated items 0 and 1, user 1 rated item 0, user 2 rated item 2;  counts = [2, 1, 1, 0]
recommend([0, 1, 2], k=2)  ->  [[2, 3], [1, 2], [0, 1]]
```
