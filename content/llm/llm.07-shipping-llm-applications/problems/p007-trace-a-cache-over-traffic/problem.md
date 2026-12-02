# Trace a cache over traffic

Chapter sections 3.1 to 3.3. A cache with a TTL and a size limit behaves in ways that are easy to get wrong in your head: an entry can leave because it is **too old** or because it is **least recently used**; a hit keeps an entry from being evicted but does **not** keep it from expiring; a request that finds an expired entry is a miss that stores a **fresh** copy.

Below is a tiny cache (the same rules as the chapter's `ResponseCache`, with a TTL of 30 virtual seconds and room for 2 entries) and ten requests with the virtual time at which each arrives. Hand-trace the program and write **every line it prints**, in order, in `answer.txt`. Do not run it. Watch these details:

- an entry is still valid when its age is **exactly** the TTL (the test is `age > TTL`);
- the key order at the end of each line shows who is next to be evicted: the **first** letter is the least recently used;
- a hit does not change the time stored with the entry;
- when an expired entry is found it is removed first, then the miss stores a new entry.

```python
from collections import OrderedDict

TTL, MAX_ITEMS = 30, 2
store = OrderedDict()                       # key -> time of the put; the FIRST key is the least recently used
hits = misses = evictions = 0


def request(t, key):
    global hits, misses, evictions
    notes = []
    stored_at = store.get(key)
    if stored_at is not None and t - stored_at > TTL:        # older than the TTL: gone
        del store[key]
        stored_at = None
        notes.append("expired")
    if stored_at is not None:
        store.move_to_end(key)
        hits += 1
        status = "HIT"
    else:
        misses += 1
        status = "MISS"
        store[key] = t
        while len(store) > MAX_ITEMS:
            old, _ = store.popitem(last=False)
            evictions += 1
            notes.append(f"evict {old}")
    print(f"t={t:>2} {key} {status:<4} {', '.join(notes)}".rstrip(), "->", "".join(store))


for t, key in [(0, "A"), (5, "B"), (10, "A"), (12, "C"), (20, "B"), (25, "C"), (30, "A"), (42, "C"), (43, "C"), (55, "A")]:
    request(t, key)
print(f"hits={hits} misses={misses} evictions={evictions} hit rate {hits / (hits + misses):.1%}")
```

## Example

If the traffic were only `(0, "A"), (5, "A")` the program would print `t= 0 A MISS -> A` and `t= 5 A HIT -> A`, and then `hits=1 misses=1 evictions=0 hit rate 50.0%`.

## After you answer

Request 7 (`A` at t=30) is a miss only because `A` was evicted at t=20. Would a cache with room for 3 entries have kept it? And request 9: what would the hit rate have been with no TTL at all? What does the TTL cost you here, and what does it buy you in a real service?
