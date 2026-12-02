## Approach

Treat the cache as a list ordered from least to most recently used, with the **time of the put** attached to every key (it never changes on a hit). For each request, check expiry first, then hit or miss, then eviction.

| t | key | store before (key@put time) | what happens | order after |
|---|---|---|---|---|
| 0 | A | empty | miss | A |
| 5 | B | A@0 | miss | A B |
| 10 | A | A@0, B@5 | age 10: hit, A becomes most recent | B A |
| 12 | C | B@5, A@0 | miss, 3 entries: evict B (least recent) | A C |
| 20 | B | A@0, C@12 | B was evicted: miss, evict A | C B |
| 25 | C | C@12, B@20 | age 13: hit | B C |
| 30 | A | B@20, C@12 | A was evicted: miss, evict B | C A |
| 42 | C | C@12, A@30 | age 30, not above the TTL: hit | A C |
| 43 | C | A@30, C@12 | age 31: expired, removed, miss, new C@43 | A C |
| 55 | A | A@30, C@43 | age 25: hit | C A |

Totals: 4 hits (requests 3, 6, 8, 10), 6 misses, 3 evictions, hit rate 40.0 %.

## What it teaches

- **LRU is about use, TTL is about age.** Request 3 saved `A` from eviction at t=12 but could not extend its life: `A@0` would have expired at t=31 had it not been evicted first.
- **The TTL boundary** is part of the contract: at age 30 the entry is served, at age 31 it is not.
- A small cache (2 entries for 3 keys) **thrashes**: `A` and `B` were each evicted just before they were needed again. Size the cache to the number of popular questions, not to a round number.

## Another way

Write the cache as a table on paper before you trace anything: it is the same method as the solution table above. Afterwards run the program and diff the output against your answer, line by line.
