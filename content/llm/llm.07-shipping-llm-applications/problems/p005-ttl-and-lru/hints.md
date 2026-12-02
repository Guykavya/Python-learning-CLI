## Hint 1

What data structure remembers **insertion order** and lets you move one item to the end in constant time? Which end will hold the entry that was used longest ago? (Look at what the starter already created.)

## Hint 2

Store `(time of the put, value)` under each key. In `get`, three things can happen: the key is unknown, the key is there but too old, or it is valid. The first two are misses (remove the old one). On a hit move the key to the end with `move_to_end`. In `put`, store, move to the end, then `popitem(last=False)` while there are too many entries.

## Hint 3

```text
get(key):  item = data.get(key)
           if item is None or now - item.time > ttl_s:  data.pop(key, None); misses += 1; return None
           data.move_to_end(key); hits += 1; return item.value
put(key, value): data[key] = (now, value); data.move_to_end(key)
                 while len(data) > max_items: data.popitem(last=False); evictions += 1
hit_rate: hits / (hits + misses)  but 0.0 when both are 0
```
