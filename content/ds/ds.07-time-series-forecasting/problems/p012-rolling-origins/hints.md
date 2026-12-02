## Hint 1

If an origin is `o`, the forecast covers observations `o` to `o + h − 1` (positions, counting from 0). What is the largest `o` for which that still fits in a series of `n` values?

## Hint 2

```text
largest allowed origin = n - h
origins = range(initial, n - h + 1, step)      (+1 because range excludes its end)
raise ValueError if the list is empty or a parameter is < 1
```
