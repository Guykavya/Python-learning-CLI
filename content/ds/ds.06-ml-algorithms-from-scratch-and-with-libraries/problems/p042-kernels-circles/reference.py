import numpy as np
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC


def circle_classifier():
    return make_pipeline(StandardScaler(), SVC(kernel="rbf"))


def rbf_kernel_matrix(A, B, gamma):
    A, B = np.asarray(A, float), np.asarray(B, float)
    d2 = (A ** 2).sum(1)[:, None] - 2 * A @ B.T + (B ** 2).sum(1)[None, :]
    return np.exp(-gamma * np.maximum(d2, 0))
