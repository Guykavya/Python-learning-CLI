# TTL and LRU

Chapter sections 3.1 and 3.4. A response cache needs two limits. A **TTL** (time to live) is a safety net for facts that age: an entry older than `ttl_s` seconds is not served any more. A **size limit with LRU eviction** bounds memory: when the cache is full, the **least recently used** entry is dropped, so the popular questions stay and the one-off ones leave.

`starter.py` gives you the class skeleton. Write `ResponseCache(clock, ttl_s=3600.0, max_items=1000)`.

## The clock

The cache never calls `time.time()`. It asks the `clock` it was given, an object with one method, `clock.time()`, that returns seconds as a float. Tests pass a virtual clock that they move by hand (`clock.sleep(seconds)` adds to it), so a whole day of traffic runs in milliseconds:

```python
class VirtualClock:
    def __init__(self, start=0.0): ...
    def time(self) -> float: ...            # virtual seconds
    def sleep(self, seconds): ...           # advances the virtual time
```

## The methods

| method | behaviour |
|---|---|
| `put(key, value)` | store `value` and remember **when** (`clock.time()`). Putting an existing key replaces the value, **restarts its TTL** and makes it the most recently used. If the cache now holds more than `max_items` entries, remove the least recently used ones (and count each in `evictions`) |
| `get(key)` | the value, or `None`. An entry is **valid while its age is at most `ttl_s`** (age = now minus the time of the `put`); older ones are removed and count as a miss. A hit makes the entry the **most recently used**, but does **not** extend its TTL. Every call counts: `hits` or `misses` |
| `hit_rate` | property: `hits / (hits + misses)`, or `0.0` before the first `get` |
| `clear()` | remove every entry; the counters stay as they are |
| `len(cache)` | the number of entries currently stored |

Attributes `hits`, `misses` and `evictions` start at 0. Values are never `None` (`None` means "not found").

## Example

```python
clock = VirtualClock()
cache = ResponseCache(clock, ttl_s=60, max_items=2)
cache.put("a", 1); cache.put("b", 2)
cache.get("a")              # 1   (a is now the most recently used)
cache.put("c", 3)           # the cache is full: b, the least recently used, is evicted
cache.get("b")              # None
clock.sleep(61)
cache.get("a")              # None: 61 seconds old, the TTL is 60
cache.hit_rate              # 1 hit out of 3 gets = 0.333...
```
