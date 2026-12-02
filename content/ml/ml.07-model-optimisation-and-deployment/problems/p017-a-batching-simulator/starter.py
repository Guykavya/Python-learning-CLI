import numpy as np


def simulate(arrivals, cost, max_batch=1, max_wait=0.0):
    """One worker, FIFO queue. arrivals: sorted times in ms. Returns (latency per request in ms, list of batch sizes).

    The worker starts a batch when it is free and a request is waiting; it then takes the requests that arrive
    within `max_wait` ms of that moment (an arrival exactly at the deadline joins), up to `max_batch`.
    A full batch starts as soon as it is full; otherwise it starts when the wait is over.
    """
    raise NotImplementedError
