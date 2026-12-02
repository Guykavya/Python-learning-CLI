## Approach

One small private writer (`_write`) adds the sequence number and appends a line; the public methods decide **what** each event keeps. Contents are reduced to sizes at the point of logging, so no later code can leak them by accident. Append mode plus continuing `seq` makes the file a growing record that is never rewritten; a gap or reordering in `seq` would show tampering or a lost write.

## Code

```python
class EventLog:
    def __init__(self, path):
        self.path = Path(path)
        self.seq = len(self.read())

    def _write(self, event, **info):
        self.seq += 1
        row = {"seq": self.seq, "event": event, **info}
        with self.path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
        return row

    def result(self, step, tool, is_error, content):
        return self._write("result", step=step, tool=tool, is_error=is_error, size=len(content))
```

(The other methods follow the same pattern; full code in `reference.py`.)

## Cost

One small append per event; `read` is `O(size of the log)`.

## Another way

Log a **hash** of the content (`sha256`) instead of only its size: an auditor can then prove which version of a file was read or written without the log containing it. Python's `logging` module with a JSON formatter and a `Filter` that redacts does the same job in larger programs.
