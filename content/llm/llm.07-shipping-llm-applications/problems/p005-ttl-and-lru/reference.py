from collections import OrderedDict


class ResponseCache:
    def __init__(self, clock, ttl_s=3600.0, max_items=1000):
        self.clock, self.ttl_s, self.max_items = clock, ttl_s, max_items
        self._data = OrderedDict()                   # key -> (time of the put, value); the first item is the least recently used
        self.hits = self.misses = self.evictions = 0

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

    def clear(self):
        self._data.clear()

    def __len__(self):
        return len(self._data)

    @property
    def hit_rate(self):
        total = self.hits + self.misses
        return self.hits / total if total else 0.0
