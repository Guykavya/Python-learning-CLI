import numpy as np
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC


def circle_classifier():
    return make_pipeline(StandardScaler(), SVC(kernel="linear"))


def rbf_kernel_matrix(A, B, gamma):
    return np.asarray(A, float) @ np.asarray(B, float).T
