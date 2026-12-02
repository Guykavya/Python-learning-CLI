## Approach

The record is a plain dictionary that the handle edits while the body runs. The context manager creates the folder, yields the handle,
and in `finally` writes the record, so the file exists whether the body finished or failed. The `except` branch only labels the status
and re-raises with a bare `raise`: a tracker must never swallow the user's error.

## Code

```python
@contextlib.contextmanager
def tracked_run(root, name, params, data_file):
    root = pathlib.Path(root)
    root.mkdir(parents=True, exist_ok=True)
    run_id = f"run{len(list(root.iterdir())) + 1:03d}"
    folder = root / run_id
    folder.mkdir()
    record = {...}                      # run_id, name, started, params, metrics, artifacts, data, env
    t0 = time.time()
    run = RunHandle(record, folder)
    try:
        yield run
        record["status"] = "FINISHED"
    except Exception as e:
        record["status"] = f"FAILED: {e}"
        raise
    finally:
        record["seconds"] = round(time.time() - t0, 2)
        (folder / "run.json").write_text(json.dumps(record, indent=2), encoding="utf-8")
```

## Complexity

Constant work per run, plus hashing the data file and counting the entries of `root` (`O(entries)`).

## Another way

Count with a loop over existing names and take the maximum number plus one (safer if a run folder is ever deleted: with the
chapter's rule, deleting `run002` out of three makes the next run collide with `run003`). A UUID per run removes the problem
altogether and is what MLflow does.
