## Hint 1

The offline score comes from `pipeline.predict_proba(frame)`. In `_score`, which lines try to do again what the pipeline already does
(scaling, one-hot encoding)? Compare the `plan_order` with the order the pipeline's one-hot encoder uses (alphabetical).

## Hint 2

You could fix the two mistakes in the copy (remove `* 100`, sort the plan names). Why would that be fragile when the model is
retrained with a new category or another scaler? What does the model object already contain that makes the whole function a few lines?

## Hint 3

```text
_score(model, customers):
    frame = DataFrame([c.model_dump() for c in customers]) with the columns in the order COLUMNS
    return model.predict_proba(frame)[:, 1]
```
