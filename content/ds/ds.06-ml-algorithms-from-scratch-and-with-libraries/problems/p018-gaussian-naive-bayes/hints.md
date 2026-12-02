## Hint 1

The log of a normal density is `−½ log(2πσ²) − (x − μ)² / (2σ²)`. Under the naive assumption the log-likelihood of a row is the **sum** over
features. Why is `exp(jll) / exp(jll).sum()` dangerous when `jll` is about −100,000?

## Hint 2

```text
eps = var_smoothing * var(X, axis=0).max()
theta_[k] = X[y == c_k].mean(0);  var_[k] = X[y == c_k].var(0) + eps
jll = log(prior) - 0.5*sum(log(2*pi*var_), axis=1) - 0.5*sum((X[:, None, :] - theta_)**2 / var_, axis=2)
proba = exp(jll - logsumexp(jll, axis=1, keepdims=True))
```
