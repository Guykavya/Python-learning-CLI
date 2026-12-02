## Hint 1

What is this search looking for: the first index where `a[i] >= x`, or any index where `a[i] == x`? Which one decides the update `hi = mid` when `a[mid]` equals `x`?

## Hint 2

Rule: if `a[mid] < x` then `lo = mid + 1`, otherwise `hi = mid`. The loop runs while `lo < hi`. Trace each target in its own table, and write the line for `mid` **before** you apply the update.

## Hint 3

```
for x in 2, 7, 8:
    print "x =", x
    lo, hi = 0, 8
    while lo < hi:
        mid = (lo + hi) // 2
        print "  lo mid hi a[mid]"      (two spaces first)
        if a[mid] < x: lo = mid + 1 else: hi = mid
    print "  answer", lo
```
The answer line is printed after the last probe, with the same two-space indent.
