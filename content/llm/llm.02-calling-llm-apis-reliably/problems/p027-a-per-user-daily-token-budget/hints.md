## Hint 1

Store the usage in a dictionary keyed by `(user, day)` (a `defaultdict(int)` saves a few lines). `check` only compares; `record` only adds. `run` combines them: in which order, and what happens to the bookkeeping if `call()` raises?

## Hint 2

```text
run: check(user, day, estimated)
     try: result, tokens = call()   except Exception as e: record(getattr(e, "tokens_billed", 0)); raise
     record(tokens); return result
```
