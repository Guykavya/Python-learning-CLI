# Result and the `?` idea

Rust has no exceptions. A function that can fail returns a `Result`: `Ok(value)` when it worked, `Err(error)`
when it did not. The `?` operator (chapter section 6.3) means: "if this is an `Err`, **return it from the
current function right now**; otherwise take the value out and go on".

Copy `starter.py` to `solution.py` and write:

1. Two classes, `Ok(value)` and `Err(error)`, with `==` support (`Ok(1) == Ok(1)`; an `Ok` never equals an
   `Err`, even if the payloads are equal) and an `is_ok()` method (`True` for `Ok`, `False` for `Err`).
   Store the payloads in `.value` and `.error`. A `__repr__` such as `Ok(1)` makes failures readable.
2. A function `run_steps(start, steps)`. `steps` is a list of functions. Each takes the current value and
   returns `Ok(new_value)` or `Err(error)`.
   - Run the steps **in order**, feeding each one the value inside the previous `Ok`.
   - Stop at the **first** `Err` and return that same `Err`; the later steps must **not run**.
   - If every step succeeds return `Ok(final_value)`. With no steps, return `Ok(start)`.

This is a loop version of `step1(x)?` then `step2(...)?` and so on.

**Example**

```python
def positive(n):
    return Ok(n) if n > 0 else Err("not positive")

def double(n):
    return Ok(n * 2)

run_steps(5, [double, positive])      # Ok(10)
run_steps(-1, [positive, double])     # Err('not positive')
run_steps(7, [])                      # Ok(7)
```
