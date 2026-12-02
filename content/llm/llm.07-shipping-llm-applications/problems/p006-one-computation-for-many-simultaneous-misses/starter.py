import threading


class FlightCache:
    def __init__(self):
        self._lock = threading.Lock()       # protects the dictionaries below; never hold it while compute() runs
        self._data = {}                     # key -> stored value
        self._inflight = {}                 # key -> whatever you need to wait for the thread that is computing it

    def get(self, key):
        """The stored value or None. Never computes."""
        raise NotImplementedError

    def get_or_compute(self, key, compute):
        """Return the value for key, running compute() at most once for all simultaneous callers."""
        raise NotImplementedError
