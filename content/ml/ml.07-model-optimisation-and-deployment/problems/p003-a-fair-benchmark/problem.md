# A fair benchmark

Chapter sections 2.2 and 2.3. A single timing is a lie: the first calls are slow (caches, lazy initialisation) and the rest are noisy.
A fair benchmark **warms up** first, then times many calls, then reports **percentiles** instead of one number.

Write `bench(fn, x, warmup=10, repeat=100, clock=time.perf_counter)`:

1. Call `fn(x)` `warmup` times **without timing** (and without reading the clock).
2. Then call `fn(x)` `repeat` times. Around each call read `clock()` before and after; the duration in **milliseconds** is
   `(after - before) * 1000` (`clock` returns seconds).
3. Sort the durations and return a dict with `"mean"`, `"p50"` and `"p95"`, using exactly this rule (it is the kit of section 9.2):
   `p50 = sorted_times[n // 2]` and `p95 = sorted_times[int(n * 0.95)]`, where `n = repeat`.

The `clock` argument is there so that a test can pass a **fake clock** with known durations, and the answers become exact. Never assert a
real millisecond value in a test: the machine decides it.

## Example

Timings of 5, 1, 4, 2, 3 ms sort to `[1, 2, 3, 4, 5]`: the mean is 3.0, `p50 = sorted[2] = 3`, `p95 = sorted[int(4.75)] = sorted[4] = 5`.
