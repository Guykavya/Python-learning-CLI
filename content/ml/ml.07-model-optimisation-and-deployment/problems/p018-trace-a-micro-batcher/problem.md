# Trace a micro-batcher

Chapter sections 6.2 and 6.3. The loop below is the simulator of problem 17 with printing added. The cost of a batch of `b` requests is
`2 + b` ms (a fixed 2 ms plus 1 ms per request), a batch holds at most 3 requests, and a partial batch waits up to 1 ms.

Hand-trace the program and write **every line it prints**, in order, in `answer.txt`. Do not run it first. Rules to apply:

- A batch starts at `start = max(free_at, arrival of the first waiting request)`.
- It takes the requests that arrived by `start + max_wait` (an arrival exactly at that instant joins), at most 3.
- If it is **full** (3 requests) it begins when the last member has arrived; otherwise it begins at `start + max_wait`.
- Times print with 1 decimal, the mean with 2.

```python
def cost(b):
    return 2 + b


arrivals = [0.0, 0.5, 1.0, 1.5, 9.0]
max_batch, max_wait = 3, 1.0

free_at, i, number = 0.0, 0, 0
latency = [0.0] * len(arrivals)
while i < len(arrivals):
    start = max(free_at, arrivals[i])
    j = i
    while j < len(arrivals) and j - i < max_batch and arrivals[j] <= start + max_wait:
        j += 1
    size = j - i
    begin = max(start, arrivals[j - 1]) if size == max_batch else start + max_wait
    done = begin + cost(size)
    number += 1
    print(f"batch {number}: requests {list(range(i, j))} begin {begin:.1f} done {done:.1f}")
    for k in range(i, j):
        latency[k] = done - arrivals[k]
    free_at, i = done, j

print("latencies", " ".join(f"{x:.1f}" for x in latency))
print(f"worst {max(latency):.1f} mean {sum(latency) / len(latency):.2f}")
```

## Example

For `arrivals = [0.0, 4.0]` with the same settings: batch 1 is `[0]` (the request at 4.0 is too late), it begins at `0.0 + 1.0 = 1.0`
and is done at `1.0 + 3 = 4.0`. Batch 2 starts at 4.0.

## After you answer

Which request had the longest wait, and which of the two settings (`max_batch`, `max_wait`) would you change first to reduce it? What
does the lone request 4 pay for the policy, although nobody else is there?
