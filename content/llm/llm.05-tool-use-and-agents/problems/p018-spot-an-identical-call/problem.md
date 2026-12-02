# Spot an identical call

Chapter sections 5.1 and 5.3. A model that asks for the same thing again and again (because it did not get what it wanted) never stops by itself. The loop counts identical requests and stops the run on the **Nth** one, before running it. "Identical" must not depend on the order in which the model happened to write the keys.

Write:

1. `canonical(args)` -> `json.dumps(args, sort_keys=True, separators=(",", ":"), ensure_ascii=False)`: one stable text per set of arguments (nested dicts sorted too; list order kept).
2. `RepeatTracker(max_repeats=3)`: raise `ValueError` if `max_repeats < 2`. Methods:
   - `record(tool, args)` counts one request for the key `tool + "|" + canonical(args)` and returns `True` when that count has reached `max_repeats` (stop the run), else `False`;
   - `count(tool, args)` -> how many times that exact request was recorded (0 if never).

Counts are over the whole run, not only consecutive requests (a model cycling `list_dir`, `read_file`, `list_dir`, `read_file`, `list_dir` is caught on the third `list_dir`). Each tracker has its own counts.

## Example

```python
t = RepeatTracker(max_repeats=3)
t.record("list_dir", {"path": "inbox"})                 # False
t.record("list_dir", {"path": "inbox"})                 # False
t.record("list_dir", {"path": "inbox"})                 # True  -> stop: loop_detected
canonical({"dst": "b", "src": "a"})                     # '{"dst":"b","src":"a"}'
```
