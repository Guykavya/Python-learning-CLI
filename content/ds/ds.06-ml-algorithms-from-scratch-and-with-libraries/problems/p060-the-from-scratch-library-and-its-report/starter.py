import numpy as np
import pandas as pd
from scipy import special
from sklearn.base import BaseEstimator, ClassifierMixin, ClusterMixin, RegressorMixin, TransformerMixin
from sklearn.utils.validation import check_is_fitted

# Paste or rewrite your classes from p004, p056, p057, p058 and p059 here, then write comparison_report.


class LinearRegressionGD(RegressorMixin, BaseEstimator):
    def __init__(self, learning_rate=0.1, max_iter=100000, tol=1e-10):
        self.learning_rate = learning_rate
        self.max_iter = max_iter
        self.tol = tol


class LogisticRegressionNewton(ClassifierMixin, BaseEstimator):
    def __init__(self, C=1.0, max_iter=50, tol=1e-10):
        self.C = C
        self.max_iter = max_iter
        self.tol = tol


class GaussianNB(ClassifierMixin, BaseEstimator):
    def __init__(self, var_smoothing=1e-9):
        self.var_smoothing = var_smoothing


class KMeans(ClusterMixin, BaseEstimator):
    def __init__(self, n_clusters=8, init="k-means++", n_init=10, max_iter=300, seed=0):
        self.n_clusters = n_clusters
        self.init = init
        self.n_init = n_init
        self.max_iter = max_iter
        self.seed = seed


class PCA(TransformerMixin, BaseEstimator):
    def __init__(self, n_components=2):
        self.n_components = n_components


def comparison_report(seed=0):
    return pd.DataFrame(columns=["model", "metric", "ours", "sklearn", "max_diff", "ok"])
