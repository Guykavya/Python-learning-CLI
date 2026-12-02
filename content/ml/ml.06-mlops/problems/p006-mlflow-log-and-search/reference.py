import mlflow


def log_run(tracking_uri, experiment, run_name, params, auc_by_step, summary):
    """Log params, one auc per step and a summary.json artifact. Returns the run id."""
    mlflow.set_tracking_uri(tracking_uri)
    mlflow.set_experiment(experiment)
    with mlflow.start_run(run_name=run_name) as run:
        mlflow.log_params(params)
        for step, value in enumerate(auc_by_step):
            mlflow.log_metric("auc", value, step=step)
        mlflow.log_dict(summary, "summary.json")
    return run.info.run_id


def best_run(tracking_uri, experiment, metric, higher_is_better=True):
    """Run id with the best LATEST value of metric; None if no run has it."""
    mlflow.set_tracking_uri(tracking_uri)
    order = "DESC" if higher_is_better else "ASC"
    runs = mlflow.search_runs(experiment_names=[experiment], order_by=[f"metrics.{metric} {order}"], output_format="list")
    runs = [r for r in runs if metric in r.data.metrics]
    return runs[0].info.run_id if runs else None
