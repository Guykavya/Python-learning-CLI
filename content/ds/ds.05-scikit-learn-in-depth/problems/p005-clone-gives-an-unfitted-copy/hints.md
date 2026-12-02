## Hint 1

`fit` returns the object itself. What does that make `m.fit(X, y) is m`?

## Hint 2

After `clone`, the copy has the same `alpha` but no `coef_`. Changing the copy's parameters leaves the original alone.
