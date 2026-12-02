# Ridge in closed form

Chapter section 2.7. Ridge minimises `‖y − Xw − b‖² + α‖w‖²`. scikit-learn does **not** penalise the intercept. The trick: centre `X` and
`y`, solve for `w` on the centred data, then recover `b`.

Write `ridge_closed(X, y, alpha)` returning `(b, w)`:

```text
Xc = X − mean(X),  yc = y − mean(y)
w  = solve(XcᵀXc + α I, Xcᵀ yc)
b  = mean(y) − mean(X) · w
```

The tests compare with `Ridge(alpha)` to 1e-8 for α in {0.1, 10, 1000}, check that α = 0 gives ordinary least squares, and that a huge α
drives `w` to 0 while `b` goes to `mean(y)` (not to 0).

## Example

```text
X = [[0], [1], [2]], y = [1, 3, 5], alpha = 0     ->   b = 1.0, w = [2.0]
same data, alpha = 1e12                            ->   w ≈ [0.0], b ≈ 3.0 (the mean of y)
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
