## Approach

An `OrderedDict` is a dictionary that remembers the order of its keys, and `move_to_end` is `O(1)`. Keep the **least recently used** key at the front and the most recently used at the back: every use moves a key to the back, and eviction takes from the front. Each value is stored with the time of its `put`, so a `get` can compare the entry's age with the TTL using whatever clock the cache was given.

Two rules decide how the TTL and the LRU interact. **A hit refreshes recency but not the TTL**: recency answers "which entry can we afford to lose?", while the TTL answers "is this still true?", and a popular answer must still be recomputed from time to time. **A put restarts both**, because it stores new content.

## Code

```python
def get(self, key):
    item = self._data.get(key)
    if item is None or self.clock.time() - item[0] > self.ttl_s:
        self._data.pop(key, None)
        self.misses += 1
        return None
    self._data.move_to_end(key)
    self.hits += 1
    return item[1]

def put(self, key, value):
    self._data[key] = (self.clock.time(), value)
    self._data.move_to_end(key)
    while len(self._data) > self.max_items:
        self._data.popitem(last=False)
        self.evictions += 1
```

## Complexity

`get` and `put` are `O(1)`; memory is at most `max_items` entries. (Expired entries nobody asks for stay until they are looked up or pushed out by the size limit; a production cache also sweeps them from time to time.)

## Another way

`functools.lru_cache` gives LRU for function calls but no TTL and no virtual clock. A dictionary plus a heap of expiry times removes expired entries on schedule (more code, less memory held by dead entries). Real systems use Redis, which has both `EXPIRE` and an LRU eviction policy built in; the logic you wrote here is what it does inside.
