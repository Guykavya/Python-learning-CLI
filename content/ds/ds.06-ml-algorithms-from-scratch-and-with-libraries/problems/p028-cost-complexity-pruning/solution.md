## Approach

The pruning path lists, from the full tree to the root, every alpha at which the cheapest branch gets cut. Scoring each with
cross-validation picks how much complexity pays off. Preferring the largest alpha on a tie follows "the simplest model among equals".

## Code

```python
import numpy as np
from sklearn.model_selection import cross_val_score
from sklearn.tree import DecisionTreeClassifier


def best_ccp_alpha(X, y, cv):
    path = DecisionTreeClassifier(random_state=0).cost_complexity_pruning_path(X, y)
    alphas = path.ccp_alphas[:-1]
    scores = [np.mean(cross_val_score(DecisionTreeClassifier(ccp_alpha=a, random_state=0), X, y, cv=cv)) for a in alphas]
    top = max(scores)
    return float(max(a for a, s in zip(alphas, scores) if s == top))
```

## Cost

One full tree for the path, then `len(alphas) × folds` trees: a few hundred small trees here.

## Another way

`GridSearchCV(DecisionTreeClassifier(random_state=0), {"ccp_alpha": alphas}, cv=cv)` does the loop (it keeps the first best on ties, so sort
the alphas in decreasing order if you want the smallest tree). Pruning by alpha often beats a fixed `max_depth` because it can keep a deep
branch where it pays and cut a shallow one where it does not.
