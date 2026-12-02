## Hint 1

Why does the order of the rules matter? A run whose loss became `nan` also "did not halve its training loss": which verdict is the
useful one? Validate the input first.

## Hint 2

`any(not math.isfinite(v) for v in list(train) + list(val))` finds `nan` and `inf`. Note that every comparison with `nan` is `False`,
so the finiteness test has to come before any `>` rule.

## Hint 3

```text
if len(train) != len(val) or len(train) < 2: raise ValueError(...)
if any value not finite or train[-1] > train[0]: return "diverged"
if train[-1] > 0.5 * train[0]: return "underfit"
if val[-1] > 1.1 * min(val) or val[-1] > 2 * train[-1]: return "overfit"
return "good"
```
