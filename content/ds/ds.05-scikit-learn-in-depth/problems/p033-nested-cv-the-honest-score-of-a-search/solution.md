## Approach

Giving a `GridSearchCV` to `cross_val_score` *is* nested cross-validation: for every outer fold the search is cloned and run on the outer training part (its own inner folds choose the candidate), and only then scored on the held-out outer part, which it never saw. The inner best score is what a careless report would quote.

## Code

```python
from sklearn.base import clone
from sklearn.model_selection import cross_val_score


def nested_cv_score(search, X, y, outer):
    nested = float(cross_val_score(clone(search), X, y, cv=outer).mean())
    inner_best = float(clone(search).fit(X, y).best_score_)
    return {"inner_best": inner_best, "nested": nested, "optimism": inner_best - nested}
```

## Cost

(number of outer folds + 1) x the cost of one search.

## Another way

Report the nested score for **choosing between procedures** (for example "search over 32 candidates" against "no tuning") and fit the final model with one ordinary search on all the data. On pure noise the winner's luck was about 0.04 R2 for the 8-candidate grid of the tests, and about 0.1 for a 32-candidate grid on 80 rows (measured in an earlier test run): more candidates and fewer rows mean more optimism.
