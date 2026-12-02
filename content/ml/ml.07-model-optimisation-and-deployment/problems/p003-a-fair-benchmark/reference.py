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
