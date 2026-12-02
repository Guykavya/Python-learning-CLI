## Hint 1

What type is `run.data.params["seed"]`? Which standard-library function turns the text `"0.05"` into the float `0.05` and the text
`"True"` into the bool `True` without you writing a rule for each key?

## Hint 2

`ast.literal_eval("week 3")` fails. With which exception types? Which two must your `except` catch so that the string is kept? And
the comparison of the saved model with the retrained one: where does the saved model come from?

## Hint 3

```text
typed(v): try literal_eval(v) except (ValueError, SyntaxError): return v
run = get_run(run_id); params = {k: typed(v)}
if run.data.tags["data_sha256"] != file_sha256(data_path): raise ValueError(both hashes)
model_new, metrics_new = train_fn(params, data_path)
saved = pickle.load(file from download_artifacts(run_id=..., artifact_path="model.pkl", dst_path=tmp))
same_predictions = np.array_equal(saved.predict_proba(X)[:,1], model_new.predict_proba(X)[:,1])
```
