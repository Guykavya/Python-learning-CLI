## Hint 1

If you add a ones column and put `α` on the whole diagonal, what happens to the intercept when `α` is large? Why does centring remove the
need for a ones column at all?

## Hint 2

```text
xm, ym = X.mean(0), y.mean()
w = solve((X-xm).T @ (X-xm) + alpha*I, (X-xm).T @ (y-ym))
b = ym - xm @ w
```
