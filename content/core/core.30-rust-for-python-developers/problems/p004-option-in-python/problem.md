# Option in Python

Rust has no `null`. A value that may be missing has the type `Option<T>`: it is either `Some(x)` or `None`
(chapter section 6). Python has no `Option`, but a small class pair can model it. Section 6.4 started the
idea with `unwrap_or`. Here you build the rest.

Copy `starter.py` to `solution.py` and write two classes with **the same interface**. To avoid a clash with
Python's `None`, the empty case is called `Nothing`.

| Method | `Some(value)` | `Nothing()` |
|---|---|---|
| `map(f)` | `Some(f(value))` | `Nothing()` |
| `and_then(f)` | `f(value)` (`f` itself returns an option) | `Nothing()` |
| `unwrap_or(default)` | `value` | `default` |
| `unwrap()` | `value` | raises `ValueError("called unwrap on Nothing")` |
| `is_some()` | `True` | `False` |

Equality must work: `Some(1) == Some(1)`, `Some(1) != Some(2)`, `Nothing() == Nothing()`, and a `Some` never
equals a `Nothing` (nor a plain value such as `1`).

`Some(None)` is a valid option that holds Python's `None`: it is `Some`, not `Nothing`.

**Example**

```python
def half(n):
    return Some(n // 2) if n % 2 == 0 else Nothing()

Some(8).and_then(half).and_then(half)    # Some(2)
Some(6).and_then(half).and_then(half)    # Nothing()  (6 -> 3, and 3 is odd)
Some(4).map(str).unwrap_or("?")          # '4'
```
