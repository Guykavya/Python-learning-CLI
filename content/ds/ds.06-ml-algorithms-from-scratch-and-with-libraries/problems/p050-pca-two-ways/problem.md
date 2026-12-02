# PCA two ways

Chapter sections 11.1 and 11.2. PCA finds the directions of largest variance. Two routes give the same answer:

- **eigen route:** eigenvalues and eigenvectors of the covariance matrix `XcᵀXc / (n − 1)`;
- **SVD route** (what libraries use): `Xc = U S Vᵀ`; the rows of `Vᵀ` are the components and `S² / (n − 1)` the variances.

Write `PCAScratch(n_components)` using the SVD route (`np.linalg.svd(Xc, full_matrices=False)`):

- `fit(X)` sets `mean_`, `components_` (shape `(k, d)`), `explained_variance_` (the first `k` values of `S²/(n − 1)`) and
  `explained_variance_ratio_` (each variance divided by the **total** variance of **all** components), and returns `self`.
- `transform(X)` returns `(X − mean_) @ components_.T`.
- **Sign rule:** `v` and `−v` are the same axis. Flip each component so that its entry with the largest absolute value is **positive**
  (the rule scikit-learn applies).

Also write `eigen_variances(X, k)`: the `k` largest eigenvalues of the covariance matrix (`np.linalg.eigvalsh`), largest first.

The tests compare with `PCA(n_components, svd_solver="full")` to 1e-8 on the digits and on random data.

## Example

```text
X = [[2, 0], [0, 0], [-2, 0], [0, 1], [0, -1]]
components_ = [[1, 0], [0, 1]], explained_variance_ = [2.0, 0.5]
```
