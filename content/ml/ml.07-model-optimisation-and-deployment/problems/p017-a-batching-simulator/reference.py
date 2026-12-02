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
