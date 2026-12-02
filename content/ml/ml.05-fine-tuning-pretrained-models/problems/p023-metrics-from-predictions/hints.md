## Hint 1

For each pair `(t, p)`, add 1 to `cm[t, p]`. NumPy can do it in one call: `np.add.at(cm, (y, pred), 1)`.

## Hint 2

From the confusion matrix: `TP_c = cm[c, c]`, `FP_c = column sum − TP_c` (predicted `c` but wrong), `FN_c = row sum − TP_c`.

## Hint 3

```text
tp = diag(cm); fp = cm.sum(0) - tp; fn = cm.sum(1) - tp
den = 2*tp + fp + fn; f1 = where(den > 0, 2*tp / max(den, 1), 0); return float(f1.mean())
```
