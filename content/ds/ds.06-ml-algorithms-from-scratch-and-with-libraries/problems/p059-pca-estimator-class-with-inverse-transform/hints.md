## Hint 1

After the SVD you have every variance. How do you turn a share like 0.9 into a count? And why must the ratio divide by the total of **all**
variances, not only the kept ones?

## Hint 2

```text
var = S**2/(n-1); ratio = var / var.sum()
k = searchsorted(cumsum(ratio), share, side="right") + 1 if float in (0, 1) else int(n_components)
keep components_ = Vt[:k] (after the sign flip), explained_variance_ = var[:k], ratio[:k], all_variances_ = var
inverse_transform(Z) = Z @ components_ + mean_
```
