## Approach

Two small classes with the same methods. The "no value" class answers every question the same way without
calling the function, so a chain like `Some(x).map(...).and_then(...)` can never crash in the middle: once it is
`Nothing`, the rest of the chain is skipped.

## Code

```python
class Some:
    def __init__(self, value):
        self.value = value

    def map(self, f):
        return Some(f(self.value))

    def and_then(self, f):
        return f(self.value)

    def unwrap_or(self, default):
        return self.value

    def unwrap(self):
        return self.value

    def is_some(self):
        return True

    def __eq__(self, other):
        return isinstance(other, Some) and self.value == other.value

    def __repr__(self):
        return f"Some({self.value!r})"


class Nothing:
    def map(self, f):
        return Nothing()

    def and_then(self, f):
        return Nothing()

    def unwrap_or(self, default):
        return default

    def unwrap(self):
        raise ValueError("called unwrap on Nothing")

    def is_some(self):
        return False

    def __eq__(self, other):
        return isinstance(other, Nothing)

    def __repr__(self):
        return "Nothing()"
```

## Complexity

Every method is O(1) (plus the cost of `f`).

## Another way

One class with a flag: `Option(value, present)`. It is shorter, but the two-class form matches Rust's enum
(`Some(x)` and `None` are the two **variants**), and `isinstance` plays the role of `match`. Defining
`__eq__` without `__hash__` makes the objects unhashable; add `__hash__` if you want to put options in sets.
