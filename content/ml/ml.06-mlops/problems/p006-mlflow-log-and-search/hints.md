## Hint 1

In `log_run`, which MLflow call starts a run so that everything logged afterwards belongs to it? Which calls store a dict of
parameters, one number at a given step, and a dict as a JSON file?

## Hint 2

`search_runs` can sort for you with `order_by=["metrics.auc DESC"]`. What does `metrics.auc` hold when the metric was logged at
several steps? And what do runs that never logged `auc` look like in `run.data.metrics`?

## Hint 3

```text
log_run: set uri; set experiment; with start_run(run_name): log_params; for i, v: log_metric("auc", v, step=i); log_dict(summary, "summary.json"); return the run id
best_run: set uri; runs = search_runs(experiment_names=[experiment], order_by=[f"metrics.{metric} {DESC or ASC}"], output_format="list")
          keep runs whose data.metrics contains metric; return the first run id, or None
```
