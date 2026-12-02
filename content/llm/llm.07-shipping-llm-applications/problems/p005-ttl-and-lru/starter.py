from collections import OrderedDict


class ResponseCache:
    def __init__(self, clock, ttl_s=3600.0, max_items=1000):
        self.clock, self.ttl_s, self.max_items = clock, ttl_s, max_items
        self._data = OrderedDict()                   # key -> (time of the put, value); the first item is the least recently used
        self.hits = self.misses = self.evictions = 0

    def get(self, key):
        raise NotImplementedError

    def put(self, key, value):
        raise NotImplementedError

    def clear(self):
        raise NotImplementedError

    def __len__(self):
        raise NotImplementedError

    @property
    def hit_rate(self):
        raise NotImplementedError
