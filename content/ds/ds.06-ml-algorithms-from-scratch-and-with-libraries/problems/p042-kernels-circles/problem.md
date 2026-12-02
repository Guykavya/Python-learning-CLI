# Kernels: circles

Chapter section 9.5. Two concentric circles cannot be separated by a straight line. The RBF kernel `K(a, b) = exp(−γ‖a − b‖²)` lets an
SVM draw a curved boundary without new features.

Write two functions:

1. `circle_classifier()`: return an **unfitted** pipeline that scales the features and then uses an RBF SVM
   (`make_pipeline(StandardScaler(), SVC(kernel="rbf", ...))`; the defaults work, tune `C`/`gamma` if you like).
2. `rbf_kernel_matrix(A, B, gamma)`: the `(len(A), len(B))` matrix `exp(−γ‖a − b‖²)`, computed with the vectorised squared distances of p013.

The tests require at least 0.95 cross-validated accuracy on `make_circles(400, noise=0.1, factor=0.5, random_state=seed)` for three seeds (a
linear SVM in the same pipeline was measured at about 0.48 to 0.53), and check your kernel matrix against `SVC(kernel="precomputed")`: the
same predictions as `SVC(kernel="rbf", gamma=gamma)`.

## Example

```text
rbf_kernel_matrix([[0, 0]], [[0, 0], [1, 0]], gamma=1.0)   ->   [[1.0, 0.3679]]      (exp(0), exp(-1))
```
