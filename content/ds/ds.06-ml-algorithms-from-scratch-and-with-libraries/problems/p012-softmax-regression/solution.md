## Approach

The same structure as binary logistic regression, with one column of weights per class. The gradient of the log loss with respect to the
scores is again "prediction minus truth", `P − Y`.

## Code

```python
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
```

## Cost

`O(n·d·K)` per step; 30,000 steps on iris take about a second.

## Another way

Compare **probabilities**, not raw weights: adding the same vector to every class's weights leaves the probabilities unchanged, so
weights can differ between correct implementations. (Here the L2 penalty also pins them down, but the habit is worth keeping.)
