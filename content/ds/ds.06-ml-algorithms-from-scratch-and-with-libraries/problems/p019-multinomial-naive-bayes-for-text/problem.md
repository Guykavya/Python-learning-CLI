# Multinomial Naive Bayes for text

Chapter section 5.4. For word counts each class has a probability for every word. **Laplace smoothing** adds `α` to every count so that a
word never seen in a class does not get probability 0 (which would veto the class):

```text
P(word j | class c) = (count_cj + α) / (Σ_j count_cj + α · vocabulary size)
```

Write `MultinomialNBScratch(alpha=1.0)` with:

- `fit(X, y)` (`X` a dense count matrix, rows = documents, columns = words): sets `classes_`, `feature_log_prob_` (shape `(K, V)`, the log of
  the formula above) and `class_log_prior_` (log share of documents per class); returns `self`.
- `predict_log_proba(X)` and `predict_proba(X)`: joint log-likelihood `X @ feature_log_prob_.T + class_log_prior_`, normalised with `logsumexp`.
- `predict(X)`.

The tests compare with `sklearn.naive_bayes.MultinomialNB(alpha=...)` to 1e-10.

## Example

```text
X = [[2, 0], [0, 3]], y = [0, 1], alpha = 1
class 0: counts [2, 0] + 1 = [3, 1], total 4  ->  P(words | 0) = [0.75, 0.25]
class 1: counts [0, 3] + 1 = [1, 4], total 5  ->  P(words | 1) = [0.2, 0.8]
```
