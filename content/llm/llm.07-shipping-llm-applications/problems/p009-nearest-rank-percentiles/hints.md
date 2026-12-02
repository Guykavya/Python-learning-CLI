## Hint 1

If you sort 20 latencies, which **position** in the sorted list is "the value that at least 95 % of the values do not exceed"? Count: 95 % of 20 requests is 19 requests. Which position is that, counting from 1? And what happens to the rank when `p` is 0?

## Hint 2

The rank is `ceil(p * n / 100)`, raised to at least 1. Positions in Python start at 0, so the value is `ordered[rank - 1]`. Use `sorted(values)` so that the caller's list is untouched. Check the arguments first: an empty list and a `p` outside 0..100 are errors.

## Hint 3

```text
if not values: raise ValueError
if not 0 <= p <= 100: raise ValueError
ordered = sorted(values)                          # a copy
rank = max(1, math.ceil(p * len(ordered) / 100))  # multiply BEFORE dividing
return ordered[rank - 1]
```
