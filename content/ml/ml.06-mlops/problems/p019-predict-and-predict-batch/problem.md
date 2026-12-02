# /predict and /predict/batch

Chapter section 5.2. Write the model service as an **app factory** `create_app(model, meta)`: the fitted model and its metadata are
passed in (the model is loaded **once**, not on every request). `solution.py` already has `Customer` and `BatchRequest`. Your app must have:

| route | answer |
|---|---|
| `GET /health` | `{"status": "ok", "model_version": meta["model_version"]}` |
| `GET /metadata` | the `meta` dict as it is (it contains `model_version`, `data_sha256`, `features`, `decision_threshold`, ...) |
| `POST /predict` (body: one `Customer`) | `{"model_version": ..., "churn_probability": round(p, 6), "will_churn": p >= meta["decision_threshold"]}` |
| `POST /predict/batch` (body: `BatchRequest`) | `{"model_version": ..., "churn_probability": [round(p, 6), ...]}`, one number per customer, in order |

`model` has `predict_proba(frame)`; give it a `pandas.DataFrame` with **one row per customer and the columns in the order of
`meta["features"]`** (build it from `c.model_dump()` and select the columns). `p` is the probability of class 1 (`[:, 1]`).

The tests use a real scikit-learn pipeline and check: `/predict` agrees with the offline `predict_proba`; one batch gives exactly the
same scores as the same customers one by one; the metadata has the version and the data hash; the threshold comes from `meta`;
invalid bodies still give 422.

## Example

```python
client = TestClient(create_app(model, meta))
client.post("/predict", json={"tenure_months": 8.5, "monthly_spend": 47.0, "support_tickets": 4, "plan": "standard", "region": "north"}).json()
# {'model_version': 'v1', 'churn_probability': 0.718976, 'will_churn': True}      (your number comes from your model)
```
