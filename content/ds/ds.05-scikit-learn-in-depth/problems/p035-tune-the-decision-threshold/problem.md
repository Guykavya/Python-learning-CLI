# Tune the decision threshold

Chapter section 10. `predict` on a classifier cuts the probability at **0.5**. On a rare class that threshold is usually too high. `TunedThresholdClassifierCV` chooses the cut that maximises a metric, with cross-validation, and wraps the model so that `predict` uses it.

Write `tuned_threshold(model, X, y, scoring="f1", random_state=0)` that returns a **fitted** `TunedThresholdClassifierCV` with `cv=5`, the given `scoring` and `random_state`. After it, `search.best_threshold_` is the chosen threshold and `search.predict(X)` uses it.

## Example

```text
t = tuned_threshold(LogisticRegression(), X, y)         # about 10% positives
t.best_threshold_      # about 0.2, not 0.5
t.predict(X)           # labels cut at best_threshold_
```
