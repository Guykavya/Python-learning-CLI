# Natural frequencies

Chapter section 9.4. People understand "about 12 out of 100" better than "12.3%". The helper below turns a probability into such a sentence. Hand-trace the program and write **every line it prints**, in order, in `answer.txt`.

```python
def natural_frequency(p, n=100, lo=None, hi=None):
    if not 0 <= p <= 1:
        raise ValueError("p must be a probability between 0 and 1")
    s = f"Out of {n} people like this, about {round(p * n)} are expected to default"
    if lo is not None and hi is not None:
        s += f" (somewhere between {round(lo * n)} and {round(hi * n)})"
    return s + "."

print(natural_frequency(0.123))
print(natural_frequency(0.123, 100, 0.10, 0.15))
print(natural_frequency(0.125))
print(natural_frequency(0.0045, 1000))
try:
    print(natural_frequency(1.2))
except ValueError as e:
    print("error:", e)
```

## Example

`natural_frequency(0.2, 100, 0.17, 0.24)` returns `"Out of 100 people like this, about 20 are expected to default (somewhere between 17 and 24)."`

## After you answer

Look at the third and fourth lines. What does Python's `round` do with a value that sits exactly halfway, and is that what a reader of the sentence would expect?
