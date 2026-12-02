## Approach

`range(initial, n − h + 1, step)` is the whole rule. The `+ 1` makes the last allowed origin (`n − h`) part of the range.

## Code

```python
def origins(n, initial, step, h):
    if initial < 1 or step < 1 or h < 1:
        raise ValueError("initial, step and h must be at least 1")
    out = list(range(initial, n - h + 1, step))
    if not out:
        raise ValueError("the series is too short for even one origin")
    return out
```

## Cost

`O(number of origins)`.

## Another way

`sklearn.model_selection.TimeSeriesSplit(n_splits, test_size=h, gap=0)` also produces expanding-window splits, but it counts from the end of the series; counting from an
`initial` size with a fixed `step` is easier to write into a protocol ("1,000 days, then every 14 days").
