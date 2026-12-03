## Approach

The three bugs, each breaking one assumption of chapter section 9.2:

1. **A known end is tested again.** `bad = len(commits)` is one past the end. The search interval then contains
   the last commit as a candidate middle, so the known-bad end can be tested, and every middle shifts (on the 16
   releases it tests `Release 9` first instead of `Release 8`). The known bad end has index `len(commits) - 1`.
2. **The loop never stops.** With `bad - good >= 1`, the loop keeps going when the two are neighbours. Then
   `middle == good`, the known-good commit is tested again, `good` does not move, and the loop runs forever. The
   search is finished when `bad - good == 1`, so the condition is `> 1`.
3. **The wrong direction.** A bad middle means the first bad commit is at the middle **or before** it, so `bad`
   moves to the middle; a good middle moves `good`. The broken code swapped them.

## Code

```python
def bisect_first_bad(commits, is_bad):
    good, bad = 0, len(commits) - 1
    tested = []
    while bad - good > 1:
        middle = (good + bad) // 2
        tested.append(commits[middle])
        if is_bad(commits[middle]):
            bad = middle
        else:
            good = middle
    return commits[bad], tested
```

## Complexity

O(log n) calls of `is_bad`: each test halves the interval, so 16 commits need 4 tests and 1,000 need 10. The calls
are what costs time in real life (a build and a test run each).

## Another way

Python's `bisect` module does the same search when the answers are a sorted list: `bisect.bisect_left` on a
list of `False, ..., True` values. It needs a list of answers, though, which means testing every commit first; the
point of git bisect is to test only about `log2(n)` of them, so the loop here (or a `key=` function with
`bisect_left`, Python 3.10+) is the right shape.
