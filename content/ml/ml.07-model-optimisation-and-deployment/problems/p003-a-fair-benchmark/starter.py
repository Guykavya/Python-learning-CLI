import time


def bench(fn, x, warmup=10, repeat=100, clock=time.perf_counter):
    """Time fn(x) in milliseconds. The warm-up calls are made but not timed. `clock` returns seconds.

    Returns {"mean": ..., "p50": ..., "p95": ...}.
    """
    raise NotImplementedError
