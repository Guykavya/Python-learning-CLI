## Hint 1

Before you trace, say in words what `lo` and `hi` mean here. Which indices are still possible when `lo <= hi`? What does it mean when `lo` becomes bigger than `hi`?

## Hint 2

Make a table with the columns `lo`, `mid`, `hi`, `a[mid]`. The target is not in the list, so only two outcomes are possible at each step: `a[mid] < x` moves `lo` to `mid + 1`, otherwise `hi` moves to `mid - 1`. Compute `mid` with `//` (round down).

## Hint 3

```
lo, hi = 0, 9
repeat while lo <= hi:
    mid = (lo + hi) // 2
    write the line "lo .. mid .. hi .. a[mid] .."
    pick the update, count one probe
when the loop ends without break:
    write "not found, lo .. hi .."
write "probes .."
```
Remember: the `else` of the `while` prints only the final `lo` and `hi`, after the last probe line.
