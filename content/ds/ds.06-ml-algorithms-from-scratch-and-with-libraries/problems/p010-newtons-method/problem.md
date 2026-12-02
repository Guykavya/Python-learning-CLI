# Newton's method

Chapter section 3.3. Newton's method uses the curvature as well as the slope: `θ ← θ − H⁻¹∇`. For the objective of p009,

```text
∇ = C · X̃ᵀ(p − y) + (0, w)
H = C · X̃ᵀ diag(p(1 − p)) X̃ + diag(0, 1, ..., 1)
```

Write `logreg_newton(X, y, C=1.0, max_steps=25, tol=1e-10)` returning `(theta, steps)`:

- Start at `θ = 0`. At each step compute `∇`; if `max|∇| < tol`, stop **before** updating. Otherwise solve `H d = ∇` (use
  `np.linalg.solve`, not an inverse) and set `θ ← θ − d`.
- `steps` is the number of updates made.

The tests match `LogisticRegression(C=C, tol=1e-12, max_iter=10000)` to 1e-6 for `C` in {0.1, 1, 10} on several datasets and require fewer
than 15 updates.

## Example

The chapter's run: the gradient size fell 51 → 12.5 → 3.2 → 0.38 → 7e-3 → 2.5e-6 → 3e-13. Near the answer the number of correct digits
roughly doubles at every step.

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
