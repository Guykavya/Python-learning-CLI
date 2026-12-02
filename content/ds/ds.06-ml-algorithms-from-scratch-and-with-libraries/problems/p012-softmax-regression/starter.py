import numpy as np


def softmax(Z):
    E = np.exp(Z)
    return E / E.sum(1, keepdims=True)


def softmax_fit(X, y, C=1.0, lr=0.004, epochs=30000):
    classes = np.unique(y)
    return np.zeros((X.shape[1] + 1, len(classes))), classes


def softmax_predict_proba(W, X):
    Xt = np.column_stack([np.ones(len(X)), X])
    return softmax(Xt @ W)
