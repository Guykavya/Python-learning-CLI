## Hint 1

What does the search try to find: the smallest capacity, or the biggest? What do `ok = True` and `ok = False` tell you about the capacity `mid`?

## Hint 2

For each `mid`, first compute `days_needed(mid)` on its own: put the weights in order, and when the next one would push the load above `cap`, start a new day with load 0 and add it there. Then `d <= days` decides: `True` gives `hi = mid`, `False` gives `lo = mid + 1`.

## Hint 3

```
lo, hi = 4, 16
while lo < hi:
    mid = (lo + hi) // 2
    d = days of greedy loading with cap = mid
    print "lo hi mid days ok"      (values before the update)
    if d <= 3: hi = mid else: lo = mid + 1
print "answer", lo
```
Do one greedy loading per line on paper, never reuse the days of an earlier `mid`.
