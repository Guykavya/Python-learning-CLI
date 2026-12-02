## Hint 1

Both prediction routes need the same step: turn customers into a frame and score it. Where should that step live so you write it once?

## Hint 2

Which columns, in which order, does the model expect? Where does the app get that list? What does `predict_proba` return, and which
column is the probability of churn?

## Hint 3

```text
columns = meta["features"]
score(customers) = model.predict_proba(DataFrame([c.model_dump() for c in customers])[columns])[:, 1]
GET /health, GET /metadata (return meta)
POST /predict(customer: Customer) -> {version, round(p, 6), p >= meta["decision_threshold"]}
POST /predict/batch(req: BatchRequest) -> {version, [round(p, 6) for p in score(req.customers)]}
```
