## Hint 1

What must be saved so that a different process needs nothing but the file? What must `predict_one` build from the dict before predicting?

## Hint 2

```text
save:         joblib.dump(pipe, path)
predict_one:  model = joblib.load(path); row = DataFrame([record]); return float(model.predict(row)[0])
```
