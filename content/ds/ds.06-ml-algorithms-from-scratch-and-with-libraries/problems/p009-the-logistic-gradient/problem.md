# The logistic gradient

Chapter sections 3.1 and 3.2. scikit-learn's binary logistic regression minimises

```text
objective(θ) = ½‖w‖²  +  C · Σ [ log(1 + e^(z_i)) − y_i z_i ],     z = X̃θ,   θ = (b, w)
```

The intercept `b` is **not** penalised. Its gradient is beautifully simple:

```text
∇ = C · X̃ᵀ(σ(X̃θ) − y)  +  (0, w)
```

Write `logreg_grad(theta, X, y, C)`. `X` has no ones column (add it yourself), `theta = (b, w1, ..., wd)`, `y` holds 0/1. Return an array
shaped like `theta`.

The tests compare with a numerical gradient (finite differences of the objective) and check that the gradient is (nearly) zero at
scikit-learn's solution.

## Example

```text
theta = zeros(3), X = [[1, 2], [3, 4]], y = [0, 1], C = 1
p = [0.5, 0.5],  p − y = [0.5, −0.5]
gradient = [0.5 − 0.5, 1·0.5 − 3·0.5, 2·0.5 − 4·0.5] = [0, −1, −1]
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
