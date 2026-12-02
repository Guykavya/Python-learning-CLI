import pytest

from conftest import VirtualClock
from solution import ResponseCache


def make(ttl=60.0, size=3):
    clock = VirtualClock()
    return ResponseCache(clock, ttl_s=ttl, max_items=size), clock


def test_put_then_get():
    cache, _ = make()
    cache.put("a", "answer")
    assert cache.get("a") == "answer", "a value that was just put is returned."
    assert cache.get("missing") is None, "an unknown key gives None."


def test_entries_expire_after_the_ttl_on_the_virtual_clock():
    cache, clock = make(ttl=60)
    cache.put("a", 1)
    clock.sleep(60)
    assert cache.get("a") == 1, "an entry is valid while its age is AT MOST ttl_s: at exactly 60 s it is still served."
    clock.sleep(0.5)
    assert cache.get("a") is None, "60.5 s old with a TTL of 60: expired, so get returns None."
    assert len(cache) == 0, "an expired entry that was looked up is removed."


def test_a_hit_does_not_extend_the_ttl():
    cache, clock = make(ttl=60)
    cache.put("a", 1)
    clock.sleep(40)
    assert cache.get("a") == 1, "40 s after the put the entry is still inside the 60 s TTL and must be returned."
    clock.sleep(30)
    assert cache.get("a") is None, "the TTL counts from the put, not from the last get: 70 s after the put the entry must be gone, otherwise a popular question would never refresh."


def test_put_again_restarts_the_ttl():
    cache, clock = make(ttl=60)
    cache.put("a", 1)
    clock.sleep(50)
    cache.put("a", 2)
    clock.sleep(50)
    assert cache.get("a") == 2, "a new put replaces the value and starts a fresh TTL: 50 s old now, still valid."


def test_the_least_recently_used_entry_is_evicted():
    cache, _ = make(size=3)
    for key in "abc":
        cache.put(key, key.upper())
    cache.put("d", "D")
    assert cache.get("a") is None, "the cache holds 3 entries: adding a 4th evicts the one that has not been used for longest, 'a'."
    assert [cache.get(k) for k in "bcd"] == ["B", "C", "D"] and cache.evictions == 1 and len(cache) == 3, "b, c and d stay; exactly one eviction is counted."


def test_a_get_refreshes_recency_so_it_is_lru_not_fifo():
    cache, _ = make(size=3)
    for key in "abc":
        cache.put(key, key)
    assert cache.get("a") == "a", "reading 'a' makes it the most recently used."
    cache.put("d", "d")
    assert cache.get("b") is None, "now 'b' is the least recently used and is evicted. Evicting 'a' would be FIFO (oldest put), not LRU."
    assert cache.get("a") == "a", "reading 'a' again must still return its value: it was not evicted."


def test_a_put_of_an_existing_key_refreshes_recency_and_does_not_grow_the_cache():
    cache, _ = make(size=2)
    cache.put("a", 1)
    cache.put("b", 2)
    cache.put("a", 10)
    assert len(cache) == 2 and cache.evictions == 0, "replacing a value is not a new entry: nothing is evicted."
    cache.put("c", 3)
    assert cache.get("b") is None and cache.get("a") == 10, "after the second put of 'a', 'b' is the least recently used."


def test_hit_rate_counts_every_get():
    cache, clock = make(ttl=10)
    assert cache.hit_rate == 0.0, "before any get the hit rate is 0.0, not a ZeroDivisionError."
    cache.put("a", 1)
    cache.get("a")
    cache.get("a")
    cache.get("zzz")
    clock.sleep(11)
    cache.get("a")
    assert (cache.hits, cache.misses) == (2, 2), "an unknown key and an expired key are both misses."
    assert cache.hit_rate == pytest.approx(0.5), "hit_rate = hits / (hits + misses)."


def test_clear_removes_entries_but_keeps_the_counters():
    cache, _ = make()
    cache.put("a", 1)
    cache.get("a")
    cache.get("b")
    cache.clear()
    assert len(cache) == 0 and cache.get("a") is None, "clear removes every entry (this is how you flush the cache after a bad deploy)."
    assert cache.hits == 1 and cache.misses == 2, "the counters are history, not content: clear leaves them alone (the get after clear is one more miss)."


def test_the_size_limit_holds_for_many_puts():
    cache, _ = make(size=5)
    for i in range(100):
        cache.put(i, i)
    assert len(cache) == 5 and cache.evictions == 95, "100 puts into a cache of 5: 5 stay, 95 evictions."
    assert [cache.get(i) for i in range(95, 100)] == [95, 96, 97, 98, 99], "the five most recent entries stay."


def test_the_cache_uses_the_given_clock_not_the_real_one():
    cache, clock = make(ttl=1)
    cache.put("a", 1)
    assert cache.get("a") == 1, "no real time passes in a test: only the virtual clock moves."
    clock.sleep(2)
    assert cache.get("a") is None, "2 s after the put with ttl=1 on the virtual clock the entry must be gone."
