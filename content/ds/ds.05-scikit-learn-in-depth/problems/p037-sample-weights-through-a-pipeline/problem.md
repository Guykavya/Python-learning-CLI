# Sample weights through a pipeline

Chapter section 10. A weight says "this row counts this much". Recent listings may count more, or a row with weight 0 should be ignored. A `Pipeline` does **not** guess which step should receive the weights: you route them with `fit(X, y, <step>__sample_weight=w)`.

Write `fit_weighted(pipe, X, y, w)` for a pipeline whose last step is named `"ridge"`. It fits the pipeline on `X, y` giving the **weights to the ridge step only**, and returns the fitted pipeline.

## Example

```text
fit_weighted(pipe, X, y, [1, 1, 5, 0, ...])     # row 3 counts 5 times, row 4 not at all
```
