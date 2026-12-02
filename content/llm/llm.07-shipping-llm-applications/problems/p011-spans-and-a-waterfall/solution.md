## Approach

A span is a stopwatch with a name, started and stopped by a `with` block. Python's `contextlib.contextmanager` turns a generator into a context manager: the code before `yield` runs on entry, the code after on exit. Putting the closing code in `finally` guarantees that **a failing step still gets its end time** (the very step you most want to see in a trace), and re-raising keeps the exception on its way to the code that handles it. A tracer must never change what the program does.

Depth comes from a second list, the stack of open spans: a span's depth is the number of spans that were open when it started. Popping in `finally` keeps the stack right after a failure, so a later span is not mistaken for a child of the one that died.

The waterfall is only formatting. The indent makes nesting visible; `+start` says when the step began relative to the request; the duration says how long it ran. Reading them together, the slow step is the one with the biggest duration, and idle gaps show as steps whose start is later than the end of the one before.

## Code

```python
@contextmanager
def span(self, name):
    s = Span(name, len(self._open), self.clock.time() - self.t0)
    self.spans.append(s)
    self._open.append(s)
    try:
        yield s
    except BaseException:
        s.error = True
        raise
    finally:
        s.end = self.clock.time() - self.t0
        self._open.pop()

def waterfall(self):
    rows = []
    for s in self.spans:
        row = "  " * s.depth + s.name + f"  +{s.start * 1000:.0f}ms  {s.duration * 1000:.0f}ms"
        rows.append(row + ("  ERROR" if s.error else ""))
    return "\n".join(rows)
```

## Complexity

`O(1)` per span; `O(number of spans)` to print. Memory: one small record per step. Real systems *sample* traces (keep 1 in 100, and every failed one) because a span for every step of every request is expensive.

## Another way

Write a small class with `__enter__` and `__exit__` (the chapter's `Trace` does): same behaviour, more lines. Libraries such as OpenTelemetry give you spans, nesting through a context variable (so it works across `async` calls) and export to a trace viewer; the idea is the same one you wrote here. A decorator `@traced("llm")` can wrap whole functions when the steps are functions.
