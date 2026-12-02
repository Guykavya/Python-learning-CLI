## Approach

`log_run` is the three logging calls inside one `with mlflow.start_run(...)`. The `step` argument makes MLflow keep the whole
history of a metric, not only its last value. `best_run` asks MLflow to sort the runs by the metric, and then drops the runs that
never logged it: MLflow lists them (with a missing value) after the others in both directions, so the first run that has the metric
is the best one. If none has it, the list is empty and we return `None`.

## Code

```python
def log_run(tracking_uri, experiment, run_name, params, auc_by_step, summary):
    mlflow.set_tracking_uri(tracking_uri)
    mlflow.set_experiment(experiment)
    with mlflow.start_run(run_name=run_name) as run:
        mlflow.log_params(params)
        for step, value in enumerate(auc_by_step):
            mlflow.log_metric("auc", value, step=step)
        mlflow.log_dict(summary, "summary.json")
    return run.info.run_id


def best_run(tracking_uri, experiment, metric, higher_is_better=True):
    mlflow.set_tracking_uri(tracking_uri)
    order = "DESC" if higher_is_better else "ASC"
    runs = mlflow.search_runs(experiment_names=[experiment], order_by=[f"metrics.{metric} {order}"], output_format="list")
    runs = [r for r in runs if metric in r.data.metrics]
    return runs[0].info.run_id if runs else None
```

## Complexity

One database query for the search; the work in `log_run` is one call per step.

## Another way

`search_runs(..., output_format="pandas")` returns a DataFrame; then `df.sort_values("metrics.auc")` does the same in pandas. To judge
a run by its **best** step instead of its last, read the history with `MlflowClient().get_metric_history(run_id, "auc")` and take the
maximum yourself: for early-stopped training that is usually the number you want, and it must then be a conscious decision.
