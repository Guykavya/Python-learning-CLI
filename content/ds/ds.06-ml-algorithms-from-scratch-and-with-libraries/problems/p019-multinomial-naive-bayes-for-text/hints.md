## Hint 1

`X[y == c].sum(0)` gives the word counts of class `c`. Where does `α` go: before or after you compute the class total?

## Hint 2

```text
fc = [X[y == c].sum(0) for c in classes] + alpha       # (K, V)
feature_log_prob_ = log(fc / fc.sum(1, keepdims=True))
class_log_prior_ = log(share of documents per class)
jll = X @ feature_log_prob_.T + class_log_prior_
log_proba = jll - logsumexp(jll, axis=1, keepdims=True)
```
