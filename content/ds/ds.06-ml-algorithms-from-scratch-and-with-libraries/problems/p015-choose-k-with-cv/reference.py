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
