## Hint 1

On a mountain, what does it mean if `a[mid] < a[mid + 1]`? Is the peak to the right of `mid`, or can `mid` itself be the peak?

## Hint 2

Rising means the peak is after `mid`, so `lo = mid + 1`. Falling (the other case) means `mid` may be the peak, so `hi = mid`. The loop is `while lo < hi` and ends with `lo == hi`. Compare only `a[mid]` and `a[mid + 1]` at each step.

## Hint 3

```
lo, hi = 0, 6
while lo < hi:
    mid = (lo + hi) // 2
    if a[mid] < a[mid+1]: print "... <  ... go right" ; lo = mid + 1
    else:                 print "... >  ... go left"  ; hi = mid
print "peak index", lo, "value", a[lo]
```
The line prints the two values around the sign. Check the sign for each step before you write it.
