# PCA before a model

Chapter section 11.4. PCA as a pipeline step reduces the 64 digit pixels to a few dozen columns. Like any fitted preprocessing step it must
be fitted **inside** each cross-validation fold.

Write `pca_pipeline(k, pca_cls=PCA)` that returns an **unfitted** pipeline:
`StandardScaler()` → `pca_cls(n_components=k)` → `KNeighborsClassifier(5)`.

The tests pass a spy PCA that records how many rows it is fitted on, and check:

- the pipeline's CV accuracy on the digits with `k = 20` is within 0.02 of the same pipeline without PCA (measured while writing this
  problem: 0.937 against 0.944);
- the PCA step is fitted only on training folds (never on all 1,797 rows during cross-validation), and the fitted step keeps `k` components.

Then answer for yourself: here PCA did not **improve** accuracy. What did it buy?

## Example

```text
pipe = pca_pipeline(20)
cross_val_score(pipe, X, y, cv=5).mean()     ->  about 0.94, with 20 columns instead of 64
```
