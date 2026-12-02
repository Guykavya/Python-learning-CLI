## Hint 1

Keep two small lists on paper: the **store** (key and the time it was put, in order from least to most recently used) and the running **counters**. Before every request ask: is the key in the store? If yes, is its age (`t - time put`) greater than 30?

## Hint 2

For every request write one of three outcomes: **HIT** (move the key to the end, nothing else changes), **MISS** (the key is not there: add it at the end with time `t`; if the store now holds 3 keys, remove the first one and note `evict X`), or **MISS expired** (remove the old copy, then treat it as a miss). The line ends with the key order after the request. Request 4 is the first eviction; request 8 sits exactly on the TTL boundary.

## Hint 3

```text
t= 0 A : store empty -> MISS, [A@0]
t= 5 B : MISS, [A@0, B@5]
t=10 A : age 10 -> HIT, order becomes [B, A]
t=12 C : MISS, add C -> 3 keys, evict the first (which one?) ...
continue; at t=42 C was put at t=12: age = 30, is 30 > 30 ?
```
