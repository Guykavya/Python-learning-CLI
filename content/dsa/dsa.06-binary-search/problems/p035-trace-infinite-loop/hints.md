## Hint 1

In this loop `lo` moves to `mid`, not to `mid + 1`. Can `mid` ever be equal to `lo`? When?

## Hint 2

Trace the first steps with a table of `lo`, `hi`, `mid`. `mid` is `(lo + hi) // 2`, which rounds down. Look for a step where `lo` and `hi` are next to each other. The print shows `lo` and `hi` **after** the update, and the loop also stops after 6 steps.

## Hint 3

```
lo, hi, steps = 0, 3, 0
while lo < hi and steps < 6:
    mid = (lo + hi) // 2 ; steps += 1
    if a[mid] < 7: lo = mid else: hi = mid
    print "step", steps, "mid", mid, "lo", lo, "hi", hi
print "stopped:", "lo", lo, "hi", hi, "steps", steps
```
When a step changes nothing, the next step is the same, so you only need to repeat that line.
