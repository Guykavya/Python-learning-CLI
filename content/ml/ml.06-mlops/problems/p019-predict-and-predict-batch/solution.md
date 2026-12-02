## Approach

The factory closes over `model` and `meta`, so the model is loaded once (by whoever calls `create_app`) and each test builds its own
app. A single helper turns a list of validated customers into a one-row-per-customer frame in the order the model was trained with
(`meta["features"]`) and calls `predict_proba` once, so the single and the batch routes cannot disagree: the single route is the
batch route with one customer. Request bodies are typed with `Customer` and `BatchRequest`, so FastAPI returns 422 for invalid input
before any of your code runs.

## Code

```python
def create_app(model, meta):
    app = FastAPI(title="churn-service")
    columns = meta["features"]

    def score(customers):
        frame = pd.DataFrame([c.model_dump() for c in customers])[columns]
        return model.predict_proba(frame)[:, 1]

    @app.get("/health")
    def health():
        return {"status": "ok", "model_version": meta["model_version"]}

    @app.get("/metadata")
    def metadata():
        return meta

    @app.post("/predict")
    def predict(customer: Customer):
        p = float(score([customer])[0])
        return {"model_version": meta["model_version"], "churn_probability": round(p, 6), "will_churn": p >= meta["decision_threshold"]}

    @app.post("/predict/batch")
    def predict_batch(req: BatchRequest):
        probs = score(req.customers)
        return {"model_version": meta["model_version"], "churn_probability": [round(float(p), 6) for p in probs]}

    return app
```

## Complexity

One `predict_proba` call per request; a batch of `n` customers costs one pipeline call, not `n`. The chapter measured 11 ms per
customer for 200 single calls against 0.09 ms in one batch.

## Another way

Load the model inside `create_app(model_dir)` from `model.joblib` and `meta.json`, as the chapter's service does with environment
variables. Passing the objects in (dependency injection) is easier to test and keeps `create_app` free of file paths.
