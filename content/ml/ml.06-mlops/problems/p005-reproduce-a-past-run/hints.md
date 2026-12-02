## Hint 1

What does the record store that lets you decide, before any training, whether the data is still the data of that run?

## Hint 2

Order of the steps: read the record, compute the hash of the file you were given, compare, and only then call the function that
trains. Which exception type fits "this value is not acceptable"? What must its message contain?

## Hint 3

```text
rec = json.loads(read root/run_id/run.json)
now = file_sha256(data_path)
if now != rec["data"]["sha256"]: raise ValueError(f"... recorded {rec_hash}, now {now}")
_, metrics = run_experiment(rec["params"], data_path)
return {k: (rec["metrics"][k], metrics[k], rec["metrics"][k] == metrics[k]) for k in rec["metrics"]}
```
