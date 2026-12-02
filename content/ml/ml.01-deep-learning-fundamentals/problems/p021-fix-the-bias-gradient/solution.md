## Approach

A gradient check shows `W1` and `W2` match (error below 1e-6) while `b1` and `b2` are off by a factor of exactly `N`. The bias `b` is
broadcast over the `N` rows in `z = a W + b`, so `∂L/∂b = Σ_rows ∂L/∂z`. The mean over the batch was already taken once, in
`dlogits = (p − one_hot)/N`; `.mean(axis=0)` divides by `N` a second time.

## Code

```python
def backward(dlogits, cache, params):
    X, a1 = cache
    dW2 = a1.T @ dlogits
    db2 = dlogits.sum(axis=0)                  # was .mean(axis=0)
    dz1 = (dlogits @ params["W2"].T) * (1 - a1 ** 2)
    dW1 = X.T @ dz1
    db1 = dz1.sum(axis=0)                      # was .mean(axis=0)
    return {"W1": dW1, "b1": db1, "W2": dW2, "b2": db2}
```

## Cost

Unchanged: one sum over the batch per bias.

## Another way

Think of the bias as a weight on a constant input of 1: `db = onesᵀ dZ`, exactly like `dW = Aᵀ dZ` with `A` a column of ones. The
weight formula already sums over rows (a matrix product adds over the batch), and the bias formula must do the same.
