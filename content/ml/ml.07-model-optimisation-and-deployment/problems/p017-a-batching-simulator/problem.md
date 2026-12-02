# A batching simulator

Chapter section 6.2. A server handles one batch at a time. Batching lets it take **everything that is waiting** (up to `max_batch`) in
one go, and optionally **wait a little longer** (`max_wait` ms) for more requests to arrive. Both options add to the wait of the first
request in return for a lower cost per request. Write the simulator that shows the trade-off.

`simulate(arrivals, cost, max_batch=1, max_wait=0.0)`:

- `arrivals`: sorted arrival times in ms. `cost(b)`: the time in ms to run a batch of `b` requests.
- One worker and a FIFO queue. `free_at` is when the worker finishes its last batch (0 at the start).
- **Next batch.** Let `i` be the first request not yet served. The worker starts the batch at `start = max(free_at, arrivals[i])`.
- **Who joins.** The batch takes the requests `i, i+1, ...` that have arrived by `start + max_wait` (**an arrival exactly at that
  instant joins**), at most `max_batch` of them.
- **When it runs.** If the batch is **full** (`max_batch` requests) it begins running when its last member has arrived
  (`max(start, arrivals[last])`). Otherwise it begins at `start + max_wait`.
- It finishes at `begin + cost(size)`; every member's latency is `finish - arrival`. Then `free_at = finish`.
- Return `(latencies as a NumPy array, list of batch sizes)`.

With `max_batch = 1` this is a plain FIFO queue. The test traces a 6-request schedule by hand; trace it yourself before you code.

Use NumPy only.

## Example

```python
cost = lambda b: 1 + 0.1 * b
simulate([0, 0.2, 0.3, 5], cost, max_batch=8)                  # ([1.1, 2.1, 2.0, 1.1], [1, 2, 1])
simulate([0, 0.2, 0.3, 5], cost, max_batch=8, max_wait=1.0)    # ([2.3, 2.1, 2.0, 2.1], [3, 1])
```
