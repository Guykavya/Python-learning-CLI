from sklearn.base import clone
from sklearn.model_selection import cross_val_score


def nested_cv_score(search, X, y, outer):
    nested = float(cross_val_score(clone(search), X, y, cv=outer).mean())
    inner_best = float(clone(search).fit(X, y).best_score_)
    return {"inner_best": inner_best, "nested": nested, "optimism": inner_best - nested}
