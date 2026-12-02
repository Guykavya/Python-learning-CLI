**1. Where the items are kept.** `tee` reads from the original iterator only once. Every item it
reads is stored in an internal buffer until **all** the tee iterators have taken it. When `a` reads
items 0 to 4, `tee` pulls them from `count()` and keeps them for `b`. Then `b` gets `0` and `1` from
the buffer, not from `count()`.

**2. Why 400 MB versus 10 MB.** The buffer holds the items between the iterator that is furthest
ahead and the one that is furthest behind. In the first program `sum(big_a)` runs `big_a` to the
end while `big_b` has not moved, so `tee` must store all ten million numbers for `big_b`: that is
hundreds of megabytes. In the second program `zip` takes one item from `big_a` and one from `big_b`
in turn. They never get more than one item apart, so the buffer stays tiny and memory stays flat.

**3. The rule.** `tee` is cheap when the copies are used **side by side** and stay close together
(a "peek ahead by one", `pairwise`, zipping a stream with itself). If one copy runs far ahead of the
others, `tee` stores everything in between, which costs as much as `list()` and is slower. If you
will read one copy fully before the other, just use `list()`.

**4. The original iterator.** After `tee(it)`, the tee iterators own `it`. If I call `next(it)`
myself, that item is taken from the source without going into the buffer, so the tee copies
silently miss it. Use only the tee copies from then on.

**5. Better code.** Here two passes are not needed at all: `total = sum(range(10_000_000))` and
then `first = 0`. In general, either make the data twice (call the generator function again, or
use a `range` which is re-iterable), or compute everything in one pass, or keep a list if the data
truly must be read twice.

**Checklist: your answer should mention**
- [ ] ★ `tee` reads the source once and keeps items in a buffer until every copy has taken them
- [ ] So `b` gets `0` and `1` from the buffer, not from `count()`
- [ ] ★ `sum(big_a)` runs far ahead of `big_b`, so all ten million items are buffered (~400 MB)
- [ ] With `zip` the copies stay one item apart, so the buffer and memory stay tiny
- [ ] Rule: cheap when copies move side by side; if one runs far ahead, use `list()` instead
- [ ] Never use the original `it` after `tee`: items taken directly are missed by the copies
- [ ] Better code: make the data twice, use one pass, or just `sum(range(...))`

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
