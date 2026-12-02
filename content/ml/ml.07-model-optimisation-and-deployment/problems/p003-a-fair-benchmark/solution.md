## Approach

Warm-up calls remove the one-time costs from the numbers. The timed loop measures each call on its own, so that you can look at the
**distribution**: the median (`p50`) is what a typical request sees, the `p95` is what one request in twenty sees, and the mean is dragged
up by the slow outliers. The `clock` parameter is dependency injection: the real default is `time.perf_counter`, a test passes a function
that returns scripted values, and the percentiles become exact.

## Code

```python
import time


def bench(fn, x, warmup=10, repeat=100, clock=time.perf_counter):
    """Time fn(x) in milliseconds. The warm-up calls are made but not timed. `clock` returns seconds."""
    for _ in range(warmup):
        fn(x)
    times = []
    for _ in range(repeat):
        t0 = clock()
        fn(x)
        times.append((clock() - t0) * 1e3)
    times.sort()
    return {"mean": sum(times) / len(times), "p50": times[len(times) // 2], "p95": times[int(len(times) * 0.95)]}
```

## Complexity

`O(warmup + repeat)` calls to `fn`, plus `O(repeat log repeat)` for the sort.

## Another way

`numpy.percentile` interpolates between samples and gives slightly different values from the index rule above; both are fine as long as
you use the **same rule for every variant you compare**. Use `time.perf_counter_ns` when you need to time functions faster than a microsecond.
