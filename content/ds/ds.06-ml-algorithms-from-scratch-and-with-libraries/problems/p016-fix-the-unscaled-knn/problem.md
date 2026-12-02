# Fix the unscaled KNN

Chapter sections 4.3 and 4.4. A colleague trains a k-NN model to predict whether a customer responds to an offer from two columns:
`income` (around 60,000, spread 20,000) and `age` (20 to 70). Their `starter.py` runs without errors and prints a test accuracy, but it has
**two** bugs:

1. **No scaling.** Distances are dominated by income (differences of thousands) and age barely counts. In this data only age matters.
2. **`k` is chosen on the test set.** Every `k` is scored on `X_test, y_test` and the best one is kept, so the reported test accuracy is
   optimistic and the test set is no longer a test set.

Fix `train_knn(X_train, y_train, X_test, y_test, scaler_cls=StandardScaler)` so that it returns `(model, test_accuracy)` where:

- `model` is a fitted `Pipeline` with `scaler_cls()` **inside** it, followed by `KNeighborsClassifier`;
- `k` is chosen from `[1, 3, 5, 9, 15, 25]` by `GridSearchCV(pipe, {"kneighborsclassifier__n_neighbors": ks}, cv=5)` on the **training rows only**
  (use `make_pipeline` so the step is named `kneighborsclassifier`), and the model is the refitted best pipeline;
- the test rows are used **once**, at the end, for `test_accuracy`.

The tests pass a spy scaler (a `StandardScaler` that records every array it is fitted on) to check that it never sees a test row, check that
the chosen `k` does not change when `y_test` is shuffled, and require a test accuracy of at least 0.82 on three seeds (the buggy version
scores about 0.45 to 0.57; the fixed one about 0.88 to 0.91, measured while writing this problem).

<details><summary>How the tests make the data</summary>

```python
def people(n, seed):
    r = np.random.default_rng(seed)
    age = r.uniform(20, 70, n)
    income = r.normal(60000, 20000, n)
    y = ((age - 45) / 8 + r.normal(0, 0.7, n) > 0).astype(int)
    return np.column_stack([income, age]), y
```

</details>
