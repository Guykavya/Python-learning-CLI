# Compress digits

Chapter section 11.3. How many of the 64 pixel dimensions do the digit images really need?

Write two functions (use `sklearn.decomposition.PCA` or your p050 class):

1. `components_for_variance(X, threshold)`: the smallest `k` whose first `k` components explain **at least** `threshold` of the variance.
   It must equal `PCA(threshold, svd_solver="full").fit(X).n_components_`.
2. `reconstruction_rmse(X, k)`: fit `PCA(k)`, compress and decompress (`inverse_transform(transform(X))`), and return the root mean squared
   pixel error over all entries.

## Example

From the chapter: 95% of the variance needs 29 components; the RMS pixel error (scale 0-16) is 3.66 with 2 components, 1.41 with 20, 0.47 with 40.
