## Hint 1

What does a `@contextlib.contextmanager` function do before its `yield`, what does the `with` body do, and which part of the function
runs after the body, even when the body raised?

## Hint 2

The run number comes from counting what is already in `root` before you create the new folder. Where must `seconds` and the write of
`run.json` go so that a failing body is still recorded: in `try`, in `except` or in `finally`? And what must `except` do with the error?

## Hint 3

```text
make root; run_id = "run%03d" of (entries in root + 1); make the folder
record = {run_id, name, started (UTC iso), params, metrics {}, artifacts [], data {file, sha256}, env {python}}
try:     yield RunHandle(record, folder); record["status"] = "FINISHED"
except Exception as e:  record["status"] = "FAILED: " + str(e); raise
finally: record["seconds"] = elapsed; write run.json
```
