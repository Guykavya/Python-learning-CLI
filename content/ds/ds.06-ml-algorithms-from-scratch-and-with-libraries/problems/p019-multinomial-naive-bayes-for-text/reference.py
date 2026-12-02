import numpy as np
from scipy import special


class MultinomialNBScratch:
    def __init__(self, alpha=1.0):
        self.alpha = alpha

    def fit(self, X, y):
        X, y = np.asarray(X, float), np.asarray(y)
        self.classes_ = np.unique(y)
        fc = np.array([X[y == c].sum(0) for c in self.classes_]) + self.alpha
        self.feature_log_prob_ = np.log(fc / fc.sum(1, keepdims=True))
        self.class_log_prior_ = np.log(np.array([np.mean(y == c) for c in self.classes_]))
        return self

    def predict_log_proba(self, X):
        jll = np.asarray(X, float) @ self.feature_log_prob_.T + self.class_log_prior_
        return jll - special.logsumexp(jll, axis=1, keepdims=True)

    def predict_proba(self, X):
        return np.exp(self.predict_log_proba(X))

    def predict(self, X):
        return self.classes_[np.argmax(self.predict_log_proba(X), axis=1)]
