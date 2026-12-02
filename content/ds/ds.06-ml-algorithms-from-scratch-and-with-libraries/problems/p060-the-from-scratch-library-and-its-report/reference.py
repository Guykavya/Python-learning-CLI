import numpy as np
from scipy import special
from sklearn.base import BaseEstimator, ClassifierMixin, ClusterMixin, RegressorMixin, TransformerMixin
from sklearn.utils.validation import check_is_fitted
import pandas as pd
from sklearn import cluster, decomposition, datasets, linear_model, naive_bayes


class LinearRegressionGD(RegressorMixin, BaseEstimator):
    """Least squares by batch gradient descent on standardised features; weights in original units."""

    def __init__(self, learning_rate=0.1, max_iter=100000, tol=1e-10):
        self.learning_rate = learning_rate
        self.max_iter = max_iter
        self.tol = tol

    def fit(self, X, y):
        X, y = np.asarray(X, float), np.asarray(y, float)
        mu, sd = X.mean(0), X.std(0)
        sd = np.where(sd == 0, 1.0, sd)
        Z = np.column_stack([np.ones(len(X)), (X - mu) / sd])
        theta = np.zeros(Z.shape[1])
        for self.n_iter_ in range(1, self.max_iter + 1):
            grad = 2 / len(y) * Z.T @ (Z @ theta - y)
            theta -= self.learning_rate * grad
            if np.max(np.abs(grad)) < self.tol:
                break
        self.coef_ = theta[1:] / sd
        self.intercept_ = float(theta[0] - np.sum(theta[1:] * mu / sd))
        return self

    def predict(self, X):
        return np.asarray(X, float) @ self.coef_ + self.intercept_


class LogisticRegressionNewton(ClassifierMixin, BaseEstimator):
    """Binary logistic regression: 0.5*|w|^2 + C*sum(log loss), intercept not penalised, Newton's method."""

    def __init__(self, C=1.0, max_iter=50, tol=1e-10):
        self.C = C
        self.max_iter = max_iter
        self.tol = tol

    def fit(self, X, y):
        X = np.asarray(X, float)
        self.classes_, yb = np.unique(y, return_inverse=True)
        if len(self.classes_) != 2:
            raise ValueError("LogisticRegressionNewton needs exactly two classes")
        Xt = np.column_stack([np.ones(len(X)), X])
        theta = np.zeros(Xt.shape[1])
        reg = np.eye(Xt.shape[1])
        reg[0, 0] = 0.0
        self.n_iter_ = 0
        for _ in range(self.max_iter):
            p = special.expit(Xt @ theta)
            grad = self.C * Xt.T @ (p - yb) + reg @ theta
            if np.max(np.abs(grad)) < self.tol:
                break
            H = self.C * (Xt.T * (p * (1 - p))) @ Xt + reg
            theta = theta - np.linalg.solve(H, grad)
            self.n_iter_ += 1
        self.intercept_ = np.array([theta[0]])
        self.coef_ = theta[None, 1:]
        return self

    def decision_function(self, X):
        return np.asarray(X, float) @ self.coef_[0] + self.intercept_[0]

    def predict_proba(self, X):
        p = special.expit(self.decision_function(X))
        return np.column_stack([1 - p, p])

    def predict(self, X):
        return self.classes_[(self.decision_function(X) > 0).astype(int)]


class GaussianNB(ClassifierMixin, BaseEstimator):
    """Gaussian Naive Bayes with scikit-learn's variance smoothing."""

    def __init__(self, var_smoothing=1e-9):
        self.var_smoothing = var_smoothing

    def fit(self, X, y):
        X, y = np.asarray(X, float), np.asarray(y)
        self.classes_ = np.unique(y)
        self.n_features_in_ = X.shape[1]
        eps = self.var_smoothing * np.var(X, axis=0).max()
        self.theta_ = np.array([X[y == c].mean(0) for c in self.classes_])
        self.var_ = np.array([X[y == c].var(0) for c in self.classes_]) + eps
        self.class_prior_ = np.array([np.mean(y == c) for c in self.classes_])
        return self

    def _jll(self, X):
        check_is_fitted(self, "theta_")
        X = np.asarray(X, float)
        if X.ndim != 2 or X.shape[1] != self.n_features_in_:
            raise ValueError(f"X has {X.shape[-1]} features, but GaussianNB was fitted with {self.n_features_in_}")
        return (np.log(self.class_prior_) - 0.5 * np.sum(np.log(2 * np.pi * self.var_), axis=1)
                - 0.5 * (((X[:, None, :] - self.theta_) ** 2) / self.var_).sum(2))

    def predict_proba(self, X):
        j = self._jll(X)
        return np.exp(j - special.logsumexp(j, axis=1, keepdims=True))

    def predict(self, X):
        jll = self._jll(X)                      # checks first: self.classes_ does not exist before fit
        return self.classes_[np.argmax(jll, axis=1)]


def _sq_dist(A, B):
    return np.maximum((A ** 2).sum(1)[:, None] - 2 * A @ B.T + (B ** 2).sum(1)[None, :], 0)


class KMeans(ClusterMixin, BaseEstimator):
    """Lloyd's algorithm from given centres, or k-means++ with n_init restarts (lowest inertia wins)."""

    def __init__(self, n_clusters=8, init="k-means++", n_init=10, max_iter=300, seed=0):
        self.n_clusters = n_clusters
        self.init = init
        self.n_init = n_init
        self.max_iter = max_iter
        self.seed = seed

    def _plusplus(self, X, r):
        C = [X[r.integers(len(X))]]
        for _ in range(self.n_clusters - 1):
            d2 = _sq_dist(X, np.array(C)).min(1)
            C.append(X[r.choice(len(X), p=d2 / d2.sum())])
        return np.array(C)

    def _lloyd(self, X, C):
        n_iter = 0
        for n_iter in range(1, self.max_iter + 1):
            labels = np.argmin(_sq_dist(X, C), axis=1)
            new_C = np.array([X[labels == k].mean(0) if np.any(labels == k) else C[k] for k in range(len(C))])
            if np.array_equal(new_C, C):
                break
            C = new_C
        return labels, C, float(((X - C[labels]) ** 2).sum()), n_iter

    def fit(self, X, y=None):
        X = np.asarray(X, float)
        if isinstance(self.init, str):
            r = np.random.default_rng(self.seed)
            starts = [self._plusplus(X, r) for _ in range(self.n_init)]
        else:
            starts = [np.array(self.init, dtype=float, copy=True)]
        best = None
        for C0 in starts:
            run = self._lloyd(X, C0)
            if best is None or run[2] < best[2]:
                best = run
        self.labels_, self.cluster_centers_, self.inertia_, self.n_iter_ = best
        return self

    def predict(self, X):
        return np.argmin(_sq_dist(np.asarray(X, float), self.cluster_centers_), axis=1)


class PCA(TransformerMixin, BaseEstimator):
    """PCA by SVD, scikit-learn's sign rule; n_components may be an int or a variance share in (0, 1)."""

    def __init__(self, n_components=2):
        self.n_components = n_components

    def fit(self, X, y=None):
        X = np.asarray(X, float)
        self.mean_ = X.mean(0)
        _, S, Vt = np.linalg.svd(X - self.mean_, full_matrices=False)
        Vt = Vt * np.sign(Vt[np.arange(len(Vt)), np.argmax(np.abs(Vt), axis=1)])[:, None]
        var = S ** 2 / (len(X) - 1)
        ratio = var / var.sum()
        if isinstance(self.n_components, float) and 0 < self.n_components < 1:
            k = int(np.searchsorted(np.cumsum(ratio), self.n_components, side="right") + 1)
        else:
            k = int(self.n_components)
        self.n_components_ = k
        self.components_ = Vt[:k]
        self.explained_variance_ = var[:k]
        self.explained_variance_ratio_ = ratio[:k]
        self.all_variances_ = var
        return self

    def transform(self, X):
        return (np.asarray(X, float) - self.mean_) @ self.components_.T

    def inverse_transform(self, Z):
        return np.asarray(Z, float) @ self.components_ + self.mean_


def regression_data(seed, n=300, d=4):
    r = np.random.default_rng(seed)
    X = r.normal(size=(n, d)) * r.uniform(0.1, 10, d) + r.uniform(-5, 5, d)
    return X, X @ r.normal(size=d) + r.normal() + r.normal(0, 0.5, n)


def classification_data(seed, n=300, d=4):
    r = np.random.default_rng(seed)
    X = r.normal(size=(n, d))
    return X, (r.random(n) < 1 / (1 + np.exp(-(X @ r.normal(size=d))))).astype(int)


def comparison_report(seed=0):
    Xr, yr = regression_data(seed, n=500, d=5)
    Xc, yc = classification_data(seed, n=500, d=5)
    Xk, _ = datasets.make_blobs(n_samples=500, centers=4, random_state=seed)
    rows = []

    o, s = LinearRegressionGD().fit(Xr, yr), linear_model.LinearRegression().fit(Xr, yr)
    rows.append(("LinearRegressionGD", "R2", o.score(Xr, yr), s.score(Xr, yr),
                 np.max(np.abs(np.r_[o.intercept_, o.coef_] - np.r_[s.intercept_, s.coef_]))))
    o, s = LogisticRegressionNewton().fit(Xc, yc), linear_model.LogisticRegression(C=1.0, tol=1e-12, max_iter=10000).fit(Xc, yc)
    rows.append(("LogisticRegressionNewton", "accuracy", o.score(Xc, yc), s.score(Xc, yc),
                 np.max(np.abs(o.predict_proba(Xc) - s.predict_proba(Xc)))))
    o, s = GaussianNB().fit(Xc, yc), naive_bayes.GaussianNB().fit(Xc, yc)
    rows.append(("GaussianNB", "accuracy", o.score(Xc, yc), s.score(Xc, yc),
                 np.max(np.abs(o.predict_proba(Xc) - s.predict_proba(Xc)))))
    init = Xk[:4].copy()
    o, s = KMeans(4, init=init).fit(Xk), cluster.KMeans(4, init=init, n_init=1, algorithm="lloyd", tol=0).fit(Xk)
    rows.append(("KMeans", "inertia", o.inertia_, s.inertia_, np.max(np.abs(o.cluster_centers_ - s.cluster_centers_))))
    o, s = PCA(3).fit(Xr), decomposition.PCA(3, svd_solver="full").fit(Xr)
    rows.append(("PCA", "explained variance ratio", o.explained_variance_ratio_.sum(), s.explained_variance_ratio_.sum(),
                 np.max(np.abs(o.components_ - s.components_))))

    report = pd.DataFrame(rows, columns=["model", "metric", "ours", "sklearn", "max_diff"])
    report[["ours", "sklearn", "max_diff"]] = report[["ours", "sklearn", "max_diff"]].astype(float)
    report["ok"] = report["max_diff"] <= 1e-6
    return report
