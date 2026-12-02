## Hint 1

In a rotated sorted array one of the two halves around `mid` is always sorted. How does the program test which one, and what does `a[lo] <= a[mid]` compare?

## Hint 2

First find the sorted half. Then ask if the target lies inside that half, using its two end values. If yes, keep that half; if no, keep the other. The prints differ: a step line shows `-> lo .. hi ..` after the update, while the found line shows `lo mid hi` before.

## Hint 3

```
lo, hi = 0, 7
repeat while lo <= hi:
    mid = (lo + hi) // 2
    if a[mid] == x: print found line, stop
    if a[lo] <= a[mid]: left sorted -> test a[lo] <= x < a[mid]
    else:               right sorted -> test a[mid] < x <= a[hi]
    print "mid .. a[mid] .. side -> lo .. hi .."
```
Write the sorted-half text exactly as in the code.
