## Hint 1

Each rating nudges the five numbers involved in its prediction against the gradient of its own squared error. Why must the update of `Q[b]` use the **old** `P[a]`, and what goes wrong if you update `P[a]` first and then use it?

## Hint 2

```text
for epoch: for n in rng.permutation(len(y)):
    a, b = user, item;  e = y - (mu + bu[a] + bi[b] + P[a] @ Q[b])
    bu[a] += lr*(e - reg*bu[a]);  bi[b] += lr*(e - reg*bi[b])
    p_old = P[a].copy();  P[a] += lr*(e*Q[b] - reg*P[a]);  Q[b] += lr*(e*p_old - reg*Q[b])
    after the epoch: history_.append(training RMSE)
```
