## Hint 1

`np.column_stack([np.ones(n), X])` builds `X̃`. Which entry of `θ` is then the intercept?

## Hint 2

```text
Xt = add_ones(X)
theta = lstsq(Xt, y)[0]          # or solve(Xt.T @ Xt, Xt.T @ y)
return theta[0], theta[1:]
```
