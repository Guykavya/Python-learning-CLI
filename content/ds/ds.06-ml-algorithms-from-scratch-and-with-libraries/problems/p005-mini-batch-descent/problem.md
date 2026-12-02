# Mini-batch descent

Chapter section 2.6. Mini-batch gradient descent takes a step after every small group of rows. Each step is noisy but cheap.

Write `linreg_minibatch(X, y, lr=0.05, epochs=50, batch=32, seed=0)` that returns `theta = (b, w1, ..., wd)` as one array.
`X` is **already standardised** by the caller.

- Use `r = np.random.default_rng(seed)` for all randomness (never the global `np.random`).
- Each epoch: shuffle the row order with `r.permutation(n)`, use the step `lr / (1 + 0.1 · epoch)` (epoch counts from 0), and walk
  through the shuffled rows in groups of `batch` (the last group may be smaller).
- For a group `idx`: `θ ← θ − step · (2/len(idx)) X̃[idx]ᵀ (X̃[idx] θ − y[idx])`, with `X̃` = ones column + `X`.

The tests check: the same seed gives the same `θ`; a different seed a different one; the training MSE is within 2% of the best possible
MSE; and changing the global NumPy seed changes nothing.

## Example

```text
theta = linreg_minibatch(Z, y)           # Z standardised
mean((add_ones(Z) @ theta - y)**2)       ->  about 1.0001 x the least-squares MSE (measured on 4 seeds while writing this problem)
```

<details><summary>The data generators the tests use (chapter section 13.3)</summary>

```python
def regression_data(seed, n=300, d=4):
    r = np.random.default_rng(seed)
    X = r.normal(size=(n, d)) * r.uniform(0.1, 10, d) + r.uniform(-5, 5, d)
    return X, X @ r.normal(size=d) + r.normal() + r.normal(0, 0.5, n)


def classification_data(seed, n=300, d=4):
    r = np.random.default_rng(seed)
    X = r.normal(size=(n, d))
    return X, (r.random(n) < 1 / (1 + np.exp(-(X @ r.normal(size=d))))).astype(int)
```

</details>
