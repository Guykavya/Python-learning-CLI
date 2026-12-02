# Linear regression by gradient descent

Chapter sections 2.4 and 2.5. Gradient descent on raw columns crawls (or diverges) when the columns have different scales. Standardise
first, run gradient descent, then convert the weights back to the original units.

Write `linreg_gd(X, y, lr=0.1, epochs=10000, tol=1e-10)` that returns `(b, w, n_epochs)`:

1. Standardise: `z = (x − μ) / σ` per column (`σ` with `ddof=0`; a column with `σ = 0` keeps `σ = 1`).
2. Gradient descent on the mean squared error with a ones column: start at zeros, `θ ← θ − lr · (2/n) Z̃ᵀ(Z̃θ − y)`.
3. Stop when the **largest absolute entry of the gradient** is below `tol`, or after `epochs` steps.
   `n_epochs` is the number of steps taken.
4. Convert back: `w = w_z / σ` and `b = b_z − Σ w_z · μ / σ`.

The tests compare with `LinearRegression` to 1e-6 and check that the stopping rule actually stops early.

## Example

```text
X, y = regression_data(0)
b, w, n = linreg_gd(X, y)      ->  b, w equal LinearRegression's to 1e-6, n about 100-300 (far below 10,000)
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
