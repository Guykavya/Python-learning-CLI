# Spans and a waterfall

Chapter sections 4.1 and 4.3. A **trace** answers *where did the time go inside one request?* It is a list of **spans**: a named step with a start and an end. Spans can be **nested** (the `llm` step contains a `parse` step), and a text **waterfall** shows them one per line, indented by depth, so that the slow step is the one you see first.

`starter.py` gives you the `Span` record and the skeleton of `Trace`. Write `Trace.span(name)` (a context manager used with `with`) and `Trace.waterfall()`.

```python
trace = Trace(clock)                       # remembers clock.time() as the start of the request
with trace.span("retrieve"):               # a span starts here ...
    clock.sleep(0.25)                      # ... the work happens ...
                                           # ... and the span ends when the block ends
```

## The clock

`clock` is an object with `clock.time()` (seconds as a float) and `clock.sleep(seconds)`. Tests pass a virtual clock that only moves when somebody calls `sleep`, so every duration is exact:

```python
class VirtualClock:
    def __init__(self, start=0.0): ...
    def time(self): ...            # virtual seconds
    def sleep(self, seconds): ...  # advances the virtual time
```

## Rules

- `Trace(clock)` stores `clock` and the start time `t0 = clock.time()`. `trace.spans` is a list, **in the order the spans started**.
- Entering `with trace.span(name):` appends a `Span` to `trace.spans` with `name`, `depth` (how many spans are open around it: 0 for a top-level span), and `start` = **seconds since `t0`**. The `with` statement gives that `Span` object to `as`.
- Leaving the block sets `end` (also seconds since `t0`). `span.duration` is `end - start` (the property is already written).
- If the block **raises**, the span is still closed (it has an `end`), `span.error` becomes `True`, and the exception **keeps travelling** (do not swallow it). Spans around it that the exception passes through are marked as errors too. After the exception the nesting is correct again: the next span has the right depth.
- `trace.total` is `clock.time() - t0` (seconds so far).
- `waterfall()` returns one line per span, joined with `"\n"` (no newline at the end), in start order:

  `"  " * depth + name + f"  +{start_ms:.0f}ms  {duration_ms:.0f}ms"` and, for a span with an error, the suffix `"  ERROR"`.

  `start_ms` and `duration_ms` are the seconds times 1000. With no spans it returns `""`.

## Example

```python
clock = VirtualClock()
trace = Trace(clock)
with trace.span("request"):
    with trace.span("retrieve"):
        clock.sleep(0.25)
    with trace.span("llm"):
        clock.sleep(0.5)
print(trace.waterfall())
```

```text
request  +0ms  750ms
  retrieve  +0ms  250ms
  llm  +250ms  500ms
```
