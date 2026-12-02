## Hint 1

What happens to the first component if you forget to centre `X`? (It points at the mean.) For the sign rule: per row of `Vᵀ`, find the index
of the largest absolute entry; what is the sign of that entry?

## Hint 2

```text
mean_ = X.mean(0); U, S, Vt = svd(X - mean_, full_matrices=False)
signs = sign(Vt[arange(len(Vt)), argmax(abs(Vt), axis=1)]); Vt *= signs[:, None]
var = S**2 / (n - 1)
components_ = Vt[:k]; explained_variance_ = var[:k]; ratio = (var / var.sum())[:k]
eigen: sort(eigvalsh(cov(X, rowvar=False)))[::-1][:k]
```
