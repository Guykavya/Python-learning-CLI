## Hint 1

`record` does three things: validate (new id, known model), compute (sums over the calls, then the cost per million), and store. Which checks must happen **before** anything is stored? For `by_user`, how do you sort a dict by its values?

## Hint 2

```text
n_in = sum(i for i, _ in calls);  n_out = sum(o for _, o in calls);  cost = (n_in * p_in + n_out * p_out) / 1e6
by_user: accumulate per user for the day, then dict(sorted(items, key = -cost))
```
