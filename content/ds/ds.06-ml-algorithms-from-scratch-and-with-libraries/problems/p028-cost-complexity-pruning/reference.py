import numpy as np
from sklearn.model_selection import cross_val_score
from sklearn.tree import DecisionTreeClassifier


def best_ccp_alpha(X, y, cv):
    path = DecisionTreeClassifier(random_state=0).cost_complexity_pruning_path(X, y)
    alphas = path.ccp_alphas[:-1]
    scores = [np.mean(cross_val_score(DecisionTreeClassifier(ccp_alpha=a, random_state=0), X, y, cv=cv)) for a in alphas]
    top = max(scores)
    return float(max(a for a, s in zip(alphas, scores) if s == top))
