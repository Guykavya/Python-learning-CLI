# Selection inside the pipeline

Chapter section 7 and ds.04 section 3. Choosing the best `k` columns with the **target** is a learning step. Done on the whole table before cross-validation, it leaks. Done as a pipeline step, it is refitted on the training part of every fold.

Write `selected_pipeline(k, score_func=f_regression)` that returns an unfitted `make_pipeline(...)` with three steps in this order:

1. `StandardScaler()`
2. `SelectKBest(score_func, k=k)`
3. `Ridge()`

`score_func` is an argument so that the tests can pass in a scoring function that records how many rows it is shown. Use it as given.

## Example

```text
pipe = selected_pipeline(3)
cross_val_score(pipe, X, y, cv=3)       # selection is redone on each training part (2/3 of the rows)
pipe.set_params(selectkbest__k=5)       # the step is named "selectkbest"
```
