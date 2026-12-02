## Hint 1

Which of the five functions can you finish and test first without any of the others? (Start with `train_and_track` and `reproduce`: run
them on a small CSV that you make yourself with `make_customers`, copied from the chapter.) What must be inside the **one** MLflow run,
and what must you do before it starts?

## Hint 2

`reproduce` is `train_and_track` read backwards: what do you read from the run, in which order do you check things, and what has to be
converted back from strings? For the service: the model is loaded **outside** the request functions; one helper scores a list of
customers and also writes the log lines. For the log: which standard-library module turns a dict into a line, and what is the shape
of one line?

## Hint 3

```text
train_and_track: df = read_csv; tr, te = split(stratify); pipe = fit on tr; auc on te
                 with start_run: log_params, set_tag data_sha256, log_metric auc, version, dump model.joblib + meta.json, log_artifact(meta.json)
reproduce:       run = get_run; compare tag with file_sha256(data) else RuntimeError("data changed ..."); typed params; same split and fit; return (run auc, new auc, pipe)
create_app:      load model + meta once; score(customers): frame[meta features] -> predict_proba[:, 1]; append one JSON line per customer; routes as in problem 19
read_prediction_log: one json.loads per non-empty line -> DataFrame
drift_report:    as problem 28
```
