# Build: model service with drift monitoring

Chapter section 9 (the project). Build the loop of the chapter as one small module: **track** a training run, **serve** the model and
**log** every prediction, **monitor** the log for drift, and **reproduce** the tracked run. `solution.py` already contains the pieces you
wrote in earlier problems: `file_sha256`, `build_pipeline(params)`, `psi_numeric`, `psi_categorical`, `Reference`, `first_alert_day`,
`Customer` and `BatchRequest`. Write the five functions that are marked `NotImplementedError`.

## 1. `train_and_track(params, data_path, model_dir, tracking_uri, experiment="churn")`

`params = {"C": 0.05, "seed": 0, "test_size": 0.25}`. Read the CSV with pandas, split it with
`train_test_split(df, test_size=..., random_state=seed, stratify=df["churned"])`, fit `build_pipeline(params)` on the columns
`NUM + CAT`, and compute the test **AUC**. Then, inside **one MLflow run** (`mlflow.set_tracking_uri(tracking_uri)`,
`mlflow.set_experiment(experiment)`):

- log the params, set the tag `data_sha256` to `file_sha256(data_path)`, log the metric `auc`;
- version = `f"run-{run_id[:8]}"`;
- write `model_dir/model.joblib` (`joblib.dump` of the fitted pipeline; create the folder) and `model_dir/meta.json` with the keys
  `model_name` (`"churn-model"`), `model_version`, `mlflow_run_id`, `data_sha256`, `features` (`NUM + CAT`), `decision_threshold`
  (`0.5`), `trained_rows` (rows of the training part) and `auc` (rounded to 5 decimals); `mlflow.log_artifact` the `meta.json`;
- return `{"run_id": ..., "auc": auc, "version": version}`.

(Never `mlflow.sklearn.log_model`: it does not fit in the runner's memory. The test creates the experiment with its own artifact
folder.)

## 2. `reproduce(run_id, data_path, tracking_uri)`

Read the run from MLflow. If its tag `data_sha256` differs from `file_sha256(data_path)`, raise `RuntimeError` whose message contains
`"data changed"`. Otherwise convert the parameters back (`C` and `test_size` to `float`, `seed` to `int`), repeat the split and the fit,
and return `(recorded_auc, new_auc, pipeline)`.

## 3. `create_app(model_dir, pred_log)`

Load `model.joblib` and `meta.json` **once**. Routes (the same contract as problem 19): `GET /health`, `GET /metadata`, `POST /predict`,
`POST /predict/batch`. Every scored customer is appended to the file `pred_log` as **one JSON line**:
`{"ts": time.time(), "request_id": <one id per request>, "model_version": ..., "score": round(p, 6), **customer fields}`.

## 4. `read_prediction_log(path)`

The JSONL file as a `pandas.DataFrame`, one row per line, in file order.

## 5. `drift_report(ref, window, scores, min_rows=300, psi_alert=0.2)`

As in problem 28: `"insufficient data"` below `min_rows`; otherwise the PSI of every feature (`psi_numeric` for the numbers with
`ref.values` and `ref.edges`, `psi_categorical` for plan and region with `ref.shares`), `alerts` = sorted names above `psi_alert`,
`status` `"DRIFT"` or `"ok"`, and `score_psi`. Return `{"status", "n", "psi", "alerts", "score_psi"}` (`insufficient data` returns
`{"status", "n", "alerts"}` only).

## What the test does

It trains and tracks a model on 4,000 customers, reproduces the run (and refuses changed data), serves the model, sends **30 days of 500
customers** (a price change from day 15: spend +25%, more premium customers), reads the prediction log, cuts it into days, builds the
`Reference` from the training data and the model's scores, and expects: no false alarm on days 1-14, and the first alert (two DRIFT days
in a row) on day **15 to 17**, naming `monthly_spend`.

**Memory.** This project loads scikit-learn, pandas, MLflow and FastAPI together, which uses most of the runner's 1 GiB limit
(measured peak: about 0.95 GiB). Import only what the starter already imports.

## Example

```python
rec = train_and_track(params, "train.csv", "model_v1", "sqlite:///mlflow.db")      # {'run_id': '...', 'auc': 0.67..., 'version': 'run-d83e7e11'}
recorded, new, pipe = reproduce(rec["run_id"], "train.csv", "sqlite:///mlflow.db")  # recorded == new
```
