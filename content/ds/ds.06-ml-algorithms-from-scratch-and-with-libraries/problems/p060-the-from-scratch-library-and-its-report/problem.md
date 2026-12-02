# The from-scratch library and its report

Chapter section 13 (the module project, `scratchml`). This problem is the module's `build` assessment. Put five algorithms, each from a
different family, into **one** `solution.py`, each as a scikit-learn-style estimator (mixin first, then `BaseEstimator`; `__init__` only
stores its arguments):

| class | family | must match |
|---|---|---|
| `LinearRegressionGD(learning_rate=0.1, max_iter=100000, tol=1e-10)` | iterative optimiser (p004) | `LinearRegression`: `coef_`, `intercept_` to 1e-6 |
| `LogisticRegressionNewton(C=1.0, max_iter=50, tol=1e-10)` | second-order optimiser (p056) | `LogisticRegression(C, tol=1e-12, max_iter=10000)`: `coef_` to 1e-6, `predict_proba` to 1e-7 |
| `GaussianNB(var_smoothing=1e-9)` | probabilistic model (p057) | `GaussianNB`: `var_`, `predict_proba` to 1e-9 |
| `KMeans(n_clusters=8, init="k-means++", n_init=10, max_iter=300, seed=0)` | clustering (p058) | `KMeans(init=centres, n_init=1, algorithm="lloyd", tol=0)`: labels, centres |
| `PCA(n_components=2)` | matrix decomposition (p059) | `PCA(svd_solver="full")`: variances, components (sign rule), transform |

Then add `comparison_report(seed=0)`, which builds fresh data **inside the function** (copy the generators below into your file) and returns a
`pandas.DataFrame` with the columns `model, metric, ours, sklearn, max_diff, ok`, one row per class **in the table's order**:

| model | data | metric (ours, sklearn) | max_diff |
|---|---|---|---|
| `LinearRegressionGD` | `regression_data(seed, n=500, d=5)` | `"R2"`: `score` on the same rows | max abs difference of `(intercept, coef)` |
| `LogisticRegressionNewton` (C = 1) | `classification_data(seed, n=500, d=5)` | `"accuracy"` | max abs difference of `predict_proba` |
| `GaussianNB` | the classification data | `"accuracy"` | max abs difference of `predict_proba` |
| `KMeans` | `make_blobs(n_samples=500, centers=4, random_state=seed)`, init = first 4 rows | `"inertia"` | max abs difference of the centres |
| `PCA` (3 components) | the regression `X` | `"explained variance ratio"`: sum of the 3 ratios | max abs difference of `components_` |

`ok` is `max_diff <= 1e-6`. All numbers are floats. The report is computed, never typed by hand.

The tests are the chapter's match tests (section 13.3) over three seeds, plus checks of the report.

<details><summary>The data generators the tests use (chapter section 13.3)</summary>

```python
def regression_data(seed, n=300, d=4):
    r = np.random.default_rng(seed)
    X = r.normal(size=(n, d)) * r.uniform(0.1, 10, d) + r.uniform(-5, 5, d)
    return X, X @ r.normal(size=d) + r.normal() + r.normal(0, 0.5, n)


def classification_data(seed, n=300, d=4):
    r = np.random.default_rng(seed)
    X = r.normal(size=(n, d))
    return X, (r.random(n) < 1 / (1 + np.exp(-(X @ r.normal(size=d))))).astype(int)
```

</details>


## What to hand in besides the tests (chapter section 13.5)

For each algorithm, two or three sentences on the detail you had to get exactly right to match, and one deliberate bug with the failing test
message it produced. Breaking your own code on purpose is how you check that a test can fail.
