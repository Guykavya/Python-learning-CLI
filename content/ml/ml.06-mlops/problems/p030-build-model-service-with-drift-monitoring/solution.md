## Approach

The project is the chapter's loop in five functions, and each one is a piece you have already written:

1. **Track**: one MLflow run holds the parameters, the data hash (a **tag**, because it is text about the run, not a setting), the metric
   and the exported `meta.json`. The exported model folder (`model.joblib` + `meta.json`) is the unit the service loads, and its
   `mlflow_run_id` ties the served model back to the run.
2. **Reproduce**: read the run, check the data hash **first**, convert the parameters back from strings, repeat the same split and fit.
   The result must be bit-identical, which is true because every random source is seeded by a recorded parameter.
3. **Serve and log**: the model is loaded once; one `score` helper is used by both routes; each customer becomes one JSON line with the
   request id, the model version, the score and the input fields. The log is the raw material of monitoring: it holds what production
   **actually** saw.
4. **Monitor**: cut the log into days, compare each day with the `Reference` built from the training data, and apply the alert rule.
   A window below `min_rows` is "insufficient data", not an alert.
5. The test closes the loop: a price change injected on day 15 is detected on day 16 from the log alone, and it names the feature
   that moved.

## Code

The solution is `reference.py`; its core pieces are:

```python
def train_and_track(params, data_path, model_dir, tracking_uri, experiment="churn"):
    mlflow.set_tracking_uri(tracking_uri); mlflow.set_experiment(experiment)
    df = pd.read_csv(data_path); tr, te = _split(df, params)
    pipe = build_pipeline(params).fit(tr[NUM + CAT], tr[TARGET])
    auc = float(roc_auc_score(te[TARGET], pipe.predict_proba(te[NUM + CAT])[:, 1]))
    with mlflow.start_run() as run:
        mlflow.log_params(params); mlflow.set_tag("data_sha256", file_sha256(data_path)); mlflow.log_metric("auc", auc)
        ...                                  # version, model.joblib, meta.json, log_artifact
    return {"run_id": run.info.run_id, "auc": auc, "version": version}
```

and the service helper that scores **and** logs:

```python
def score(customers):
    frame = pd.DataFrame([c.model_dump() for c in customers])[columns]
    probs = model.predict_proba(frame)[:, 1]
    request_id = uuid.uuid4().hex[:12]
    with open(pred_log, "a", encoding="utf-8") as f:
        for c, p in zip(customers, probs):
            f.write(json.dumps({"ts": time.time(), "request_id": request_id, "model_version": meta["model_version"], "score": round(float(p), 6), **c.model_dump()}) + "\n")
    return probs
```

## Complexity

Training and reproduction cost one fit each; serving is one `predict_proba` per request; the monitor is linear in the rows of the log.
The whole test runs in about 5 seconds.

## Another way

In the full project of the chapter a candidate model is retrained for the new world, passed through `should_promote` on a holdout from
that world, and released by switching the model folder with the old one kept for rollback; the monitor's `Reference` then moves with
the model. Extensions worth building next: a scheduled monitor that exits non-zero on `DRIFT`, a shadow model scored on the same
requests, and a join of the log with outcomes once labels arrive, to chart the AUC by cohort week.
