## Approach

Separate **per-request** time from **per-second** work. Batching trades one for the other: the machine is used better (higher
throughput), but each request now rides together with the others (higher latency) and may wait for the batch to fill.

## The numbers

Throughput is `batch / time`: `1 / 0.6 ms = 1,670`, `8 / 1.6 ms = 5,000`, `64 / 8 ms = 8,000` per second. The latency of a request is
at least the call time: 0.6, 1.6 and 8.0 ms. The throughput rose 4.8 times while the latency rose 13 times.

## Complexity

Not applicable: this is a reasoning problem. The cost model of section 6.1 (`cost(b) = fixed + per_item * b`) explains the table: the
fixed part is shared by the whole batch, so throughput improves with `b`, but the time of every call grows with `b`.

## Another way

Look at it as a queue: the right batch size depends on the arrival rate. Problem 17 builds the simulator that shows it.
