# PCA estimator class with inverse transform

Chapter sections 11.2, 11.3 and 13.2. Write `PCA(n_components=2)`, inheriting `TransformerMixin` then `BaseEstimator`:

- `n_components` is an int, **or** a float in `(0, 1)`: then keep the smallest number of components whose explained variance ratio sums to
  at least that share (scikit-learn's rule: `np.searchsorted(cumulative_ratio, share, side="right") + 1`).
- `fit(X)` sets `mean_`, `components_` (sign rule: the largest |entry| of each component positive), `explained_variance_`,
  `explained_variance_ratio_`, `n_components_`, and `all_variances_` (the variances of **all** components); returns `self`.
- `transform(X) = (X − mean_) @ components_.T`; `inverse_transform(Z) = Z @ components_ + mean_`. `fit_transform` comes from the mixin.

Then a fact to verify: the reconstruction loses **exactly** the dropped variance. For the training data

```text
‖X − inverse_transform(transform(X))‖²  /  (n − 1)   =   sum of the variances of the dropped components
```

The tests match `sklearn.decomposition.PCA(svd_solver="full")` (including the float form) and check that identity to a relative 1e-8.

## Example

On the digits, `PCA(0.9)` keeps 21 components (scikit-learn agrees), and the squared reconstruction error divided by `n − 1` equals the sum of the
other 43 variances.
