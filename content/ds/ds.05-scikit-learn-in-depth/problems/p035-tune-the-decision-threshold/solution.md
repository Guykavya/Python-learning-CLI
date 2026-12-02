## Approach

For each cross-validation fold the wrapper fits the model, scores many thresholds on the held-out rows and keeps the one with the best mean score; by default it then refits the model on all the data and stores the threshold in `best_threshold_`.

## Code

```python
from sklearn.model_selection import TunedThresholdClassifierCV


def tuned_threshold(model, X, y, scoring="f1", random_state=0):
    return TunedThresholdClassifierCV(model, scoring=scoring, cv=5, random_state=random_state).fit(X, y)
```

## Cost

Five fits plus one refit; the threshold search itself is cheap.

## Another way

`FixedThresholdClassifier(model, threshold=0.2)` fixes a threshold that comes from a business rule (a cost table) instead of a metric (ds.04).
