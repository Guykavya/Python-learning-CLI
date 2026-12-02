## Hint 1

There are two functions with different meanings of `hi`. In `closed`, is `hi` a possible answer index? In `half_open`, is it? Say that first for each function.

## Hint 2

Trace each target twice, once per function, with its own table of `lo`, `mid`, `hi`. `closed` stops at once when `a[mid] == x`. `half_open` never stops early: when `a[mid] < x` it moves `lo` to `mid + 1`, otherwise it sets `hi = mid`, and it stops only when `lo == hi`.

## Hint 3

```
for x in 9, 10, 1, 14:
    closed:    lo, hi = 0, 6 ; while lo <= hi ; collect mid each step
    half_open: lo, hi = 0, 7 ; while lo < hi  ; collect mid each step
    print x, "closed", (probes, result), "half-open", (probes, result)
```
Print each result as Python prints a tuple: a list, a comma, a number, in round brackets.
