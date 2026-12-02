## Approach

A document's log-likelihood under class `c` is `Σ_j count_j · log P(word j | c)`: a matrix product for all documents at once. Smoothing
makes every word possible in every class.

## Code

```python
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
```

## Cost

Fit `O(n·V)`, predict `O(n·V·K)`. With a sparse count matrix (what `CountVectorizer` returns) the same code works with `X @ ...` on the
sparse matrix and is very fast.

## Another way

`ComplementNB` estimates each class's word probabilities from the documents of all **other** classes; it is often better on unbalanced text data.
