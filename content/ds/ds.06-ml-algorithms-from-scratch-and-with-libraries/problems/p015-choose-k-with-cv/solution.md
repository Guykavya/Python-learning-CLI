## Approach

Training accuracy rewards memorising, so it always prefers `k = 1`. Cross-validation scores each `k` on rows the model did not see, which
exposes the overfitting.

## Code

```python
import numpy as np
from sklearn.model_selection import cross_val_score
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def train_accuracy(X, y, k):
    m = make_pipeline(StandardScaler(), KNeighborsClassifier(k)).fit(X, y)
    return float(m.score(X, y))


def best_k(X, y, ks, cv):
    scores = {k: float(np.mean(cross_val_score(make_pipeline(StandardScaler(), KNeighborsClassifier(k)), X, y, cv=cv))) for k in ks}
    best = max(scores.values())
    return min(k for k in ks if scores[k] == best), scores
```

## Cost

`len(ks) × folds` fits; for k-NN a fit is free and each fold's prediction costs `O(n²·d / folds)`.

## Another way

`GridSearchCV(pipe, {"kneighborsclassifier__n_neighbors": ks}, cv=cv)` does the same loop and refits the best model on all rows. It breaks
ties by the order of the grid (first best wins), so sort `ks` first if you want "smallest k".
