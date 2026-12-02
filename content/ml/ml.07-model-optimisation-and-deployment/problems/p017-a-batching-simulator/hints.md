## Hint 1

Take the example with `max_batch=8`. Request 0 arrives at 0 and the worker is idle. Who else has arrived at time 0? When is the worker free
again, and who is waiting then? Write the sequence of batches on paper before coding.

## Hint 2

The loop is "while requests remain": compute `start`, then count how many requests may join (a second small loop or a search), then decide
`begin` (full batch or not), then update `free_at` and the latencies of the members. What do `max_batch = 1` and `max_wait = 0` do to
each step?

## Hint 3

```text
free_at = 0; i = 0
while i < n:
    start = max(free_at, arrivals[i])
    j = i
    while j < n and j - i < max_batch and arrivals[j] <= start + max_wait: j += 1
    size = j - i
    begin = max(start, arrivals[j-1]) if size == max_batch else start + max_wait
    done = begin + cost(size)
    latency[i:j] = done - arrivals[i:j];  sizes.append(size);  free_at = done;  i = j
```
