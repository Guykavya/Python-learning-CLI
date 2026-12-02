## Approach

Every key is in one of three states: **stored**, **in flight** (a leader is computing it) or **unknown**. The lock protects the two dictionaries that record those states and nothing else. Deciding the role (return the stored value, wait, or lead) is one short critical section; the slow `compute()` runs **outside** it, so a leader of key `"a"` never blocks the leader of key `"b"`.

Followers sleep on an `Event` that belongs to the flight, so they use no CPU and wake the moment the leader finishes. The leader records either a value or an exception on the flight object and sets the event **after** it has updated the dictionaries. The ordering matters: a thread that arrives right after the event is set must find the value in `_data` (success) or no flight at all (failure, so it starts a new computation). Storing the value and deleting the flight happen in the same critical section for the same reason.

An error is shared with the waiters (they were promised an answer for this moment, and a second `compute()` against a sick provider would only add load) but is never stored, so the next request tries again.

## Code

```python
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
            flight.value = compute()
        except BaseException as exc:
            flight.error = exc
        with self._lock:
            if flight.error is None:
                self._data[key] = flight.value
            del self._inflight[key]
        flight.done.set()
    else:
        flight.done.wait()
    if flight.error is not None:
        raise flight.error
    return flight.value
```

## Complexity

`O(1)` bookkeeping per call, one `compute()` per key and failure, regardless of how many threads ask. Memory: one small flight object per key while it is being computed.

## Another way

The chapter's `ResponseCache.get_or_compute` keeps one `Lock` per key: followers queue on the key's lock, then find the value in the cache. It is shorter, but when `compute` fails each queued follower calls `compute` again in turn (a retry storm against a failing provider), which is why this version shares the failure instead. In `asyncio` code the same idea is a dictionary of `Task` objects: followers `await` the leader's task. Libraries call this pattern *single flight* (Go's `singleflight`) or *request coalescing*.
