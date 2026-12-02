## Approach

The colleague's `_score` is a second copy of the preprocessing, and it disagrees with the first in two places: the spend is multiplied
by 100 (the units bug) and the plan columns are in the order `premium, basic, standard` while the model learned
`basic, premium, standard` (the column-order bug: every number is valid, only the meaning of each column is wrong). Neither raises an
exception, which is why only a parity test finds them. The robust fix is not to repair the copy but to **delete it**: the fitted
pipeline already contains the scaler, the one-hot encoder and the model, so one call to `predict_proba` on a frame with the right
columns is identical to training by construction.

## Code

```python
def _score(model, customers):
    frame = pd.DataFrame([c.model_dump() for c in customers])[COLUMNS]
    return model.predict_proba(frame)[:, 1]
```

## Complexity

Same as before: one `predict_proba` call per request, which also scales to batches.

## Another way

If speed really is the reason (the pipeline is slow), keep one code path and make **it** faster: export the fitted pipeline to ONNX
(ml.07), or write the features once in a library that both training and serving import. Whatever you choose, keep the golden-set
parity test in CI so that the next "optimisation" is caught on the same day.
