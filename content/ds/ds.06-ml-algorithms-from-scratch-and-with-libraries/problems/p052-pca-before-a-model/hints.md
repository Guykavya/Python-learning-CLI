## Hint 1

Why does the scaler come **before** the PCA here? (What does PCA's first component become when one column has much bigger numbers?)

## Hint 2

```text
return make_pipeline(StandardScaler(), pca_cls(n_components=k), KNeighborsClassifier(5))
```
The pipeline refits every step on each fold's training rows by itself; that is the whole point.
