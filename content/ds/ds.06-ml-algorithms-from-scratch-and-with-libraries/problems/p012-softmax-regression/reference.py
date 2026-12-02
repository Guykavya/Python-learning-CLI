import numpy as np


def softmax(Z):
    Z = np.asarray(Z, float)
    E = np.exp(Z - Z.max(axis=1, keepdims=True))
    return E / E.sum(axis=1, keepdims=True)


def softmax_fit(X, y, C=1.0, lr=0.004, epochs=30000):
    X = np.asarray(X, float)
    classes, y_idx = np.unique(y, return_inverse=True)
    Y = np.eye(len(classes))[y_idx]
    Xt = np.column_stack([np.ones(len(X)), X])
    W = np.zeros((Xt.shape[1], len(classes)))
    for _ in range(epochs):
        P = softmax(Xt @ W)
        G = C * Xt.T @ (P - Y)
        G[1:] += W[1:]
        W -= lr * G
    return W, classes


def softmax_predict_proba(W, X):
    Xt = np.column_stack([np.ones(len(X)), np.asarray(X, float)])
    return softmax(Xt @ W)
