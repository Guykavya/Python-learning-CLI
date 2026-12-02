## Approach

Five families, one interface. Each class reproduces one detail that decides the exact match: weights back in original units (GD), `C` on the
loss and an unpenalised intercept (logistic), `ddof=0` and relative smoothing (Naive Bayes), the assign/update order and stopping rule
(k-means), the sign convention and `n − 1` (PCA). The report compares **parameters** as well as a metric, because two models can score the
same with different parameters.

## Code

See `reference.py` of this problem (about 200 lines): the five classes as in p004, p056, p057, p058 and p059, the two generators, and
`comparison_report`.

## Cost

All tests run in a few seconds; the Newton and PCA fits are instant, gradient descent takes a few hundred steps.

## Another way

The chapter's extensions (section 13.6): add the decision tree of p025 with a **tie-aware** test (identical structure at depth ≤ 3, otherwise
equal gains at the first differing node), DBSCAN (p045) with an exact-labels test, the boosting of p033 with `min_samples_leaf=5`, and a linear
SVM (p039) with an approximate test.
