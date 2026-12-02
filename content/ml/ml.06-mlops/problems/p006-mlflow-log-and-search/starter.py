import mlflow


def log_run(tracking_uri, experiment, run_name, params, auc_by_step, summary):
    """Log params, one auc per step and a summary.json artifact. Returns the run id."""
    return None


def best_run(tracking_uri, experiment, metric, higher_is_better=True):
    """Run id with the best LATEST value of metric; None if no run has it."""
    return None
