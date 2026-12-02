# A run record by hand

Chapter section 2.1. Before using MLflow, write the smallest tracker that works. A **run** is a folder with a `run.json` that records
what was trained, with what, and what came out. `solution.py` already contains `file_sha256` from the previous problems. Write:

**`RunHandle(record, folder)`** with
- `log_metric(key, value)`: store `float(value)` in `record["metrics"][key]`;
- `log_artifact(path)`: copy the file into the run folder and append its **file name** to `record["artifacts"]`.

**`tracked_run(root, name, params, data_file)`**, a context manager (`@contextlib.contextmanager`) that

1. creates `root` if needed and a new folder `root/runNNN` where `NNN` is the number of entries already in `root` plus one,
   written with three digits (`run001`, `run002`, ...);
2. builds the record with the keys `run_id`, `name`, `started` (UTC time as an ISO string), `params`, `metrics` (empty dict),
   `artifacts` (empty list), `data` (`{"file": str(data_file), "sha256": file_sha256(data_file)}`) and `env`
   (`{"python": platform.python_version()}`);
3. yields a `RunHandle`;
4. on normal exit sets `record["status"] = "FINISHED"`; if the body raises, sets `record["status"] = "FAILED: <message>"` and **lets the
   exception go on**;
5. in every case (also on failure) sets `record["seconds"]` (a float, wall time of the body) and writes the record to
   `run.json` in the run folder with `json.dumps(record, indent=2)`.

Two runs must never share a folder.

## Example

```python
with tracked_run(root, "baseline", {"C": 1.0, "seed": 0}, data_file) as run:
    run.log_metric("auc", 0.69)
# root/run001/run.json now holds params, metrics {"auc": 0.69}, the data hash, "status": "FINISHED", ...
```
