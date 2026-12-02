# What MLflow gives back

Chapter sections 2.3 and 2.4. Data go into MLflow as Python values and come back as something else. Hand-trace the program and write
**every line it prints**, in order, in `answer.txt`. Do not run it first. (MLflow's own log messages go to the error stream and are not
part of the output.)

```python
import mlflow
from mlflow import MlflowClient

mlflow.set_tracking_uri(URI)                 # a fresh SQLite file
mlflow.set_experiment("trace-demo")

with mlflow.start_run(run_name="first") as run:
    mlflow.log_params({"lr": 0.1, "epochs": 3, "use_bias": True})
    mlflow.set_tag("stage", "dev")
    for step in range(5):
        mlflow.log_metric("loss", 1.0 / (step + 1), step=step)
    try:
        mlflow.log_param("lr", 0.2)
    except Exception as e:
        print("second log_param:", type(e).__name__)

data = mlflow.get_run(run.info.run_id).data
print(sorted(data.params.items()))
print(data.metrics)
print(data.tags["stage"])
history = MlflowClient().get_metric_history(run.info.run_id, "loss")
print([(m.step, round(m.value, 3)) for m in history])
p = data.params
print(type(p["epochs"]).__name__, p["use_bias"] == True, p["use_bias"] == "True", int(p["epochs"]) * 2, round(float(p["lr"]) * 3, 2))
print(run.info.status, mlflow.get_run(run.info.run_id).info.status)
```

## Example

For `mlflow.log_param("k", 5)` followed by `mlflow.get_run(rid).data.params["k"]`, the value you get back is the string `'5'`.

## After you answer

Why is it dangerous to rebuild a model from `data.params` without converting the values, and what did the chapter's
`reproduce_mlflow` do about it?
