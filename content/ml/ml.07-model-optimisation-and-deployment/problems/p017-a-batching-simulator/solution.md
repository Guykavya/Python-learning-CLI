## Approach

The state of the system is just two numbers: `free_at` (when the worker is free) and `i` (the next request to serve). Each loop
iteration serves one batch. The **joining rule** (arrived by `start + max_wait`, at most `max_batch`) decides the members; the **running
rule** (full: when the last member has arrived; partial: after the whole wait) decides `begin`. Everything else is subtraction.

Hand trace of the test (cost `1 + 0.5 b`, `max_batch 3`, `max_wait 0.5`, arrivals `0, 0.2, 0.4, 3.0, 3.2, 9.0`):

| batch | start | members | full? | begin | cost | finish | latencies |
|---:|---:|---|---|---:|---:|---:|---|
| 1 | 0 | 0, 0.2, 0.4 | yes | 0.4 | 2.5 | 2.9 | 2.9, 2.7, 2.5 |
| 2 | max(2.9, 3.0) = 3.0 | 3.0, 3.2 | no | 3.5 | 2.0 | 5.5 | 2.5, 2.3 |
| 3 | max(5.5, 9.0) = 9.0 | 9.0 | no | 9.5 | 1.5 | 11.0 | 2.0 |

## Code

```python
import numpy as np


def simulate(arrivals, cost, max_batch=1, max_wait=0.0):
    """One worker, FIFO queue. arrivals: sorted times in ms. Returns (latency per request in ms, list of batch sizes).

    The worker starts a batch when it is free and a request is waiting; it then takes the requests that arrive
    within `max_wait` ms of that moment (an arrival exactly at the deadline joins), up to `max_batch`.
    A full batch starts as soon as it is full; otherwise it starts when the wait is over.
    """
    arrivals = np.asarray(arrivals, dtype=float)
    n = len(arrivals)
    latency = np.empty(n)
    sizes = []
    free_at, i = 0.0, 0
    while i < n:
        start = max(free_at, arrivals[i])
        j = i
        while j < n and j - i < max_batch and arrivals[j] <= start + max_wait:
            j += 1
        size = j - i
        begin = max(start, arrivals[j - 1]) if size == max_batch else start + max_wait
        done = begin + cost(size)
        latency[i:j] = done - arrivals[i:j]
        sizes.append(size)
        free_at, i = done, j
    return latency, sizes
```

## Complexity

`O(n)` time overall (each request is added to exactly one batch) and `O(n)` memory for the answers.

## Another way

A real server (section 6.3) uses `asyncio`: a queue, a worker that collects until the batch is full or a deadline passes, and futures to
return each answer. The simulator is the right tool to **choose** `max_batch` and `max_wait` before building it.
