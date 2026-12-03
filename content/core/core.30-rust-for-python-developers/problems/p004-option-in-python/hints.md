## Hint 1

What does `map` do when there is no value inside: call `f` or skip it? What is the difference between `map`
(where `f` returns a plain value) and `and_then` (where `f` returns an option)? Which special method makes
`==` work on your own class, and what should it return when the other object is of another class?

## Hint 2

```
class Some:   __init__(value): self.value = value
              map(f):          return Some(f(self.value))
              and_then(f):     return f(self.value)
              unwrap_or(d):    return self.value
              unwrap():        return self.value
              is_some():       return True
              __eq__(other):   return isinstance(other, Some) and self.value == other.value
class Nothing: map / and_then return self-like Nothing(); unwrap_or returns the default;
              unwrap raises ValueError("called unwrap on Nothing"); is_some False;
              __eq__: isinstance(other, Nothing)
```

Add `__repr__` too: it makes a failing assertion readable (`Some(2)` instead of `<Some object at ...>`).
