## Hint 1

The velocity must survive from one call of `step` to the next. Where can an object keep a value between method calls? And why does
each parameter need its own velocity?

## Hint 2

Create `self.v = [np.zeros_like(p) for p in params]` in `__init__`. In `_update(i, g)` change only `self.v[i]`, and return the amount
to subtract; the base class does the in-place `p -= ...`.

## Hint 3

```text
__init__: call the base __init__; store momentum; one zero velocity per parameter
_update(i, g):
    v[i] = momentum * v[i] + g
    return lr * v[i]
```
