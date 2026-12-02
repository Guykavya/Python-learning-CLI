## Hint 1

Compute the margins `y * (X @ w + b)` first. Which NumPy function turns negative numbers into 0 element by element?

## Hint 2

```text
check every y is -1 or +1 (np.isin), else raise ValueError
hinge = maximum(0, 1 - y * (X @ w + b))
objective = 0.5 * w @ w + C * hinge.sum()
```
