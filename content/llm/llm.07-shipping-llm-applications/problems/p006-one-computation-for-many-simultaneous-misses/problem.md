# One computation for many simultaneous misses

Chapter section 3.4 (the cache stampede). A popular answer expires, and 500 requests arrive in the same second. They all look in the cache, all find nothing, and all call the model: 500 identical, expensive calls to produce one answer. The cure is **single flight**: the first request to miss a key becomes the **leader** and computes the answer; the others that ask for the same key **wait** and share its result.

`starter.py` gives you the class skeleton. Write `FlightCache.get_or_compute(key, compute)`.

```python
cache = FlightCache()
value = cache.get_or_compute("how long is the warranty", lambda: ask_the_model(...))
cache.get("how long is the warranty")        # the stored value, or None (no computation)
```

## Rules

- If `key` is already stored, return its value; `compute` is not called.
- If nobody is computing `key`, the caller becomes the leader: call `compute()` (with **no lock held**, because it is slow), store the result, and return it.
- If another thread is already computing `key`, **wait** for it and return **its** result. `compute` must run **once** for all of them.
- If `compute` **raises**, the exception reaches **every thread that was waiting** (the same exception: the waiters do not call `compute` again), and **nothing is stored**: the next request computes again. An error must never be cached.
- Different keys must not block each other: while one thread computes `"a"`, another thread computes `"b"` at the same time. (One big lock around `compute` would serialise the whole cache.)
- The class is used from many threads: protect your dictionaries with a `threading.Lock`, but hold it only for the quick bookkeeping, never while `compute` runs.

## How the tests work

They start 20 real threads together with a `threading.Barrier`, make `compute` wait on a `threading.Event`, give every thread a moment to arrive (a short sleep of 0.2 s, far longer than it needs), then set the event and join every thread with a **timeout**. A deadlock in your code therefore fails with a message after a few seconds instead of hanging. The results never depend on which thread is first: the answer is the same for any order.

## Example

```python
calls = []
def compute():
    calls.append(1)
    return "30 days"

# twenty threads run this at once:
cache.get_or_compute("returns", compute)         # every thread gets "30 days"
len(calls)                                       # 1
```
