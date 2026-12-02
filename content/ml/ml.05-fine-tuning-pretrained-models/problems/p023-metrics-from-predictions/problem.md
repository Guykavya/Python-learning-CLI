# Metrics from predictions

Chapter section 7.1. In the ml track the tests cannot import scikit-learn next to torch (memory), so you compute metrics yourself from
arrays of labels. Here no model is involved: the inputs are NumPy arrays (or lists) of true labels `y` and predictions `pred`, with
classes `0 .. n_classes - 1`.

Write, with NumPy only:

1. `confusion(y, pred, n_classes)`: an `int` array `(n_classes, n_classes)`, rows = true class, columns = predicted class;
2. `accuracy(y, pred)`: the share of correct predictions, as a Python `float`;
3. `macro_f1(y, pred, n_classes)`: for every class `c`, `F1_c = 2·TP / (2·TP + FP + FN)` (the harmonic mean of precision and recall
   written without divisions that can be 0/0), **0 when the denominator is 0**; return the mean over all `n_classes` classes as a
   Python `float`. A class that is never predicted has precision 0/0: your function must give that class F1 0 (or the right value
   from recall), **without any warning** and without `nan`.

The tests compare with `sklearn.metrics` (allowed here: no torch in this problem).

## Example

```python
y, pred = [0, 0, 1, 1, 2], [0, 1, 1, 1, 0]
confusion(y, pred, 3)          # [[1, 1, 0], [0, 2, 0], [1, 0, 0]]
accuracy(y, pred)              # 0.6
macro_f1(y, pred, 3)           # (0.5 + 0.8 + 0.0) / 3 = 0.4333...
```
