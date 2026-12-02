# MLflow: log and search

Chapter section 2.3. MLflow keeps runs in a **backend store** (a SQLite file here) and files in an **artifact store**. Write two
functions with `import mlflow` (use `mlflow.MlflowClient` only if you need it):

**`log_run(tracking_uri, experiment, run_name, params, auc_by_step, summary)`**
1. `mlflow.set_tracking_uri(tracking_uri)` and `mlflow.set_experiment(experiment)`;
2. start a run named `run_name`, log `params` (a dict), log the metric `"auc"` **once per step**: `auc_by_step[i]` at `step=i`, and log
   the dict `summary` as the artifact file `"summary.json"` (`mlflow.log_dict`);
3. return the run's id (`run.info.run_id`).

**`best_run(tracking_uri, experiment, metric, higher_is_better=True)`**
- among the runs of the experiment, return the **run id** of the run whose **latest** value of `metric` is best (highest, or lowest if
  `higher_is_better=False`); use `mlflow.search_runs(..., order_by=[...], output_format="list")`;
- return `None` if no run of the experiment has that metric.

Notes: the value that `search_runs` shows in `metrics.auc` is the **latest logged step**, not the best one. Runs that never logged the
metric are in the list too (their value is missing). The test uses its own SQLite file in a temporary folder; never log to the
default `./mlruns`.

## Example

```python
a = log_run(uri, "churn", "a", {"C": 1.0}, [0.50, 0.95, 0.60], {"note": "peaked early"})
b = log_run(uri, "churn", "b", {"C": 0.1}, [0.70, 0.70, 0.70], {"note": "flat"})
best_run(uri, "churn", "auc") == b          # latest values: a 0.60, b 0.70
```
