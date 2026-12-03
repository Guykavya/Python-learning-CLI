## Approach

A `for` loop with an early `return` is the Python spelling of `?`. Each step's `Ok` gives the next input; the
first `Err` leaves the function at once, unchanged, so the caller sees the real error and the loop never
runs the remaining steps.

## Code

```python
class Ok:
    def __init__(self, value):
        self.value = value

    def is_ok(self):
        return True

    def __eq__(self, other):
        return isinstance(other, Ok) and self.value == other.value

    def __repr__(self):
        return f"Ok({self.value!r})"


class Err:
    def __init__(self, error):
        self.error = error

    def is_ok(self):
        return False

    def __eq__(self, other):
        return isinstance(other, Err) and self.error == other.error

    def __repr__(self):
        return f"Err({self.error!r})"


def run_steps(start, steps):
    current = start
    for step in steps:
        result = step(current)
        if not result.is_ok():
            return result
        current = result.value
    return Ok(current)
```

## Complexity

O(k) calls for k steps, and fewer when an early step fails.

## Another way

`functools.reduce` over a helper `and_then(result, step)` gives a one-expression version, but it keeps calling
`and_then` after an error (each call just passes the `Err` along). The explicit loop is clearer and really
stops. In real Rust, `?` is a single character: `let a = step1(x)?; let b = step2(a)?;`.
