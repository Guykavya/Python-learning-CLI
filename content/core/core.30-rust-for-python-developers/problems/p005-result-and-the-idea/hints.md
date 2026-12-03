## Hint 1

What does `==` need on your own class? What should `Ok(1) == Err(1)` say? For `run_steps`: after a step runs,
how do you know whether it failed, and what do you hold on to in the success case so that the next step can use it?

## Hint 2

```
class Ok:  __init__(value) ; is_ok() -> True ;  __eq__: isinstance(other, Ok) and same value
class Err: __init__(error) ; is_ok() -> False;  __eq__: isinstance(other, Err) and same error

run_steps(start, steps):
    current = start
    for step in steps:
        result = step(current)
        if not result.is_ok():
            return result              # the early return = the "?" operator
        current = result.value
    return Ok(current)
```
