## Approach

Reproduction has two parts: **check the inputs**, then **repeat the computation**. The data hash decides the first part: a changed
file means any agreement or disagreement of the numbers would say nothing, so we stop with an error that shows both hashes. Then the
stored parameters (which include the seed and the split) are given back to the same experiment function, and every recorded metric
is compared with the new one by exact equality.

## Code

```python
def reproduce(root, run_id, data_path, run_experiment):
    rec = json.loads((pathlib.Path(root) / run_id / "run.json").read_text(encoding="utf-8"))
    now = file_sha256(data_path)
    if now != rec["data"]["sha256"]:
        raise ValueError(f"data changed since {run_id}: recorded {rec['data']['sha256']}, now {now}")
    _, metrics = run_experiment(rec["params"], data_path)
    return {k: (rec["metrics"][k], metrics[k], rec["metrics"][k] == metrics[k]) for k in rec["metrics"]}
```

## Complexity

One hash of the data file plus one training run.

## Another way

The chapter also compares the recorded scikit-learn version with the installed one and prints a warning: small numeric differences
become possible when versions differ. With a tolerance (`abs(a - b) < 1e-12`) instead of `==` you accept harmless float noise, but then
a real change of 1e-13 is invisible; with a seeded, single-threaded model exact equality is the honest check.
