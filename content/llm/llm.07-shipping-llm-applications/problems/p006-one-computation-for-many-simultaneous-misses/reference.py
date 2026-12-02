import threading


class _Flight:
    """One computation in progress: the waiters sleep on `done`, then read `value` or `error`."""

    def __init__(self):
        self.done = threading.Event()
        self.value, self.error = None, None


class FlightCache:
    def __init__(self):
        self._lock = threading.Lock()
        self._data = {}
        self._inflight = {}

    def get(self, key):
        with self._lock:
            return self._data.get(key)

    def get_or_compute(self, key, compute):
        with self._lock:
            if key in self._data:
                return self._data[key]
            flight = self._inflight.get(key)
            leader = flight is None
            if leader:
                flight = self._inflight[key] = _Flight()
        if leader:
            try:
                flight.value = compute()                  # slow work, no lock held
            except BaseException as exc:
                flight.error = exc
            with self._lock:
                if flight.error is None:
                    self._data[key] = flight.value        # only a success is stored
                del self._inflight[key]
            flight.done.set()                             # wake everybody who waited
        else:
            flight.done.wait()
        if flight.error is not None:
            raise flight.error
        return flight.value
