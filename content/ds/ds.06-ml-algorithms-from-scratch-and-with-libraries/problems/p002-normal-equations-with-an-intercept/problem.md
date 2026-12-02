# Normal equations with an intercept

Chapter section 2.3. Linear regression has an exact answer: with a column of ones in front of `X` (call it `X̃`), the weights
`θ = (b, w)` solve the normal equations `X̃ᵀX̃ θ = X̃ᵀy`.

Write two functions:

- `add_ones(X)` returns `X` with a column of ones **in front** (shape `(n, d + 1)`), without changing `X`.
- `linreg_closed(X, y)` returns `(b, w)`: the intercept as a float and the weights as an array of shape `(d,)`.
  Use `np.linalg.lstsq` (safer) or `np.linalg.solve` on the normal equations. Never `np.linalg.inv`.

The tests compare with `LinearRegression().fit(X, y)` to 1e-8 on several seeded datasets whose columns have very different scales.

## Example

```text
X = [[0], [1], [2]], y = [1, 3, 5]    ->   b = 1.0, w = [2.0]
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
