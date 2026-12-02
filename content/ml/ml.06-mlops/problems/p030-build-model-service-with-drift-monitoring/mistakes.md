- **Logging the data hash as a param**: it works, but it is text about the run and belongs in a tag; and it makes `params` differ from the
  settings dict, which `reproduce` expects (`{"C", "seed", "test_size"}`).
- **A split without `stratify` or without the seed**: the AUC changes and `reproduce` no longer reproduces.
- **Forgetting that MLflow returns strings** in `reproduce`: `test_size="0.25"` breaks `train_test_split`, `seed="0"` is not an int.
- **Loading the model inside the request function**: 30 batches would reload the file 30 times; load once in `create_app`.
- **Writing the log with `"w"`** instead of `"a"`: every request erases the previous ones, and the monitor sees one batch.
- **One line per request** instead of one per customer: the log must have a row per scored customer to be cut into days of 500 rows.
- **Logging the rounded score of a different row order**: write the lines in the order of the request.
- **`mlflow.sklearn.log_model`**: fails under the runner's memory cap; the model folder is exported with `joblib` and the metadata file
  is logged as an artifact.
- **Importing extra heavy libraries** (matplotlib, seaborn): the project already uses most of the 1 GiB limit.
