## Hint 1

What has to happen **when** the `with` block starts, and what when it ends, even if the block fails? Which Python tool turns "do A, run the block, always do B" into a function you can write with `yield`? And how would you know, at the start of a span, how deep it is?

## Hint 2

Keep a second list, `self._open`, of the spans that are currently open. At the start: `depth = len(self._open)`, create the `Span`, append it to `self.spans` **and** to `self._open`. Use `@contextmanager` and a `try / except BaseException / finally` around the `yield`: the `except` marks the error and **re-raises**, the `finally` sets `end` and pops `_open`. Times are `self.clock.time() - self.t0`.

## Hint 3

```text
@contextmanager
def span(self, name):
    s = Span(name, len(self._open), now() - t0)
    self.spans.append(s); self._open.append(s)
    try:    yield s
    except BaseException: s.error = True; raise
    finally: s.end = now() - t0; self._open.pop()

waterfall: for s in spans: "  " * s.depth + s.name + f"  +{s.start*1000:.0f}ms  {s.duration*1000:.0f}ms" + ("  ERROR" if s.error else "")
```
