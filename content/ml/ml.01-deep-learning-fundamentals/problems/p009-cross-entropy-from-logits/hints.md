## Hint 1

Write `log softmax(z)_y` as a formula: `log( e^(z_y) / Σ e^(z_j) )`. Split the log of the fraction into two terms. Which term can
overflow, and how does subtracting `m = max z` protect it?

## Hint 2

Compute the whole log-softmax matrix with `axis=1, keepdims=True`, then pick one entry per row with fancy indexing:
`log_p[np.arange(N), y]` gives the entries `(0, y[0]), (1, y[1]), ...`.

## Hint 3

```text
m = row max of z (keepdims)
log_p = z - m - log(row sum of exp(z - m))
return float(-mean(log_p[arange(N), y]))
```
