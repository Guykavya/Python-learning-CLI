## Hint 1

The SVM only ever needs similarities between points. For the circles, what does "similar" mean for two points on the same ring, far apart on
the ring? (Locally, neighbours on the ring are close; the RBF kernel only looks locally.)

## Hint 2

```text
circle_classifier: make_pipeline(StandardScaler(), SVC(kernel="rbf"))
rbf_kernel_matrix: d2 = |a|^2 - 2 A B.T + |b|^2 (clipped at 0); return exp(-gamma * d2)
```
