## Hint 1

Why does the chapter's raw run need 5,000 steps and still miss? Which single change makes 119 steps enough? And if you descend on `z`,
how does a weight on `z = (x − μ)/σ` translate into a weight on `x`?

## Hint 2

```text
mu, sd = column means and stds (sd 0 -> 1)
Z = [ones, (X - mu)/sd]; theta = zeros
for n in 1..epochs:
    grad = 2/n_rows * Z.T @ (Z @ theta - y)
    theta -= lr * grad
    if max|grad| < tol: break
w = theta[1:]/sd;  b = theta[0] - sum(theta[1:] * mu / sd)
```
