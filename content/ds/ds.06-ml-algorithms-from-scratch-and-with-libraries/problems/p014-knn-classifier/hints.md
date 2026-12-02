## Hint 1

`np.argsort(d2, axis=1)[:, :k]` gives, per row, the indices of the `k` nearest training rows. `self.y_[that]` turns indices into labels:
a `(n, k)` array. How do you get the share of class `c` in each row of it?

## Hint 2

```text
nb = y_train[argsort(d2, axis=1, kind="stable")[:, :k]]       # (n, k) labels
proba = stack([(nb == c).mean(1) for c in classes_], axis=1)
predict = classes_[argmax(proba, axis=1)]
```
