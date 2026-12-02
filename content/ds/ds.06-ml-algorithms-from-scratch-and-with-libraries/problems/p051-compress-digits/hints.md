## Hint 1

Fit one PCA with **all** components and take `np.cumsum(explained_variance_ratio_)`. Which index is the first one at or above the threshold?
(Careful: index `i` means `i + 1` components.)

## Hint 2

```text
cum = cumsum(PCA(svd_solver="full").fit(X).explained_variance_ratio_)
k = searchsorted(cum, threshold, side="right") + 1          # scikit-learn's own rule
rmse: p = PCA(k).fit(X); rec = p.inverse_transform(p.transform(X)); sqrt(mean((rec - X)**2))
```
