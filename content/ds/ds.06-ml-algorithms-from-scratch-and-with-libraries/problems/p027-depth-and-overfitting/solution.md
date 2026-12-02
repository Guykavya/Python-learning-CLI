## Approach

Training accuracy measures memorising and rises with depth until it reaches 1.0. Validation accuracy measures generalising; it rises, then
flattens or falls. The depth to keep is chosen on validation data.

## Code

```python
from sklearn.tree import DecisionTreeClassifier


def depth_curve(X_tr, y_tr, X_val, y_val, depths):
    rows = []
    for d in depths:
        m = DecisionTreeClassifier(max_depth=d, random_state=0).fit(X_tr, y_tr)
        rows.append((d, float(m.score(X_tr, y_tr)), float(m.score(X_val, y_val))))
    return rows


def best_depth(curve):
    top = max(v for _, _, v in curve)
    return next(d for d, _, v in curve if v == top)
```

## Cost

One tree per depth.

## Another way

`sklearn.model_selection.validation_curve(DecisionTreeClassifier(random_state=0), X, y, param_name="max_depth", param_range=depths, cv=5)` does
the same with cross-validation instead of one split, which is steadier on small data (one validation row of 171 is 0.6%).
