# Fix: bisect finds the wrong commit

`git bisect` is binary search over history (chapter section 9). On a straight history it works on a list:

- `commits` is a list of commit names, **oldest first**, with at least two items.
- `commits[0]` is **known good** and `commits[-1]` is **known bad**. They are never tested again.
- `is_bad(commit)` runs the test on one commit and returns `True` when it is bad. History is **monotonic**: once a
  commit is bad, every later one is bad too.

`bisect_first_bad(commits, is_bad)` keeps two indexes, the last known good and the first known bad, tests the
middle commit, and moves one of the two indexes there, until they are **neighbours**. It returns a tuple
`(first_bad_commit, tested)`, where `tested` lists the commits passed to `is_bad`, in order. On the chapter's 16
releases it must test exactly what git tested: `Release 8`, `Release 12`, `Release 10`, `Release 11`.

The function below is **wrong**. It has **three** bugs (chapter section 9.2 lists the three assumptions they break):
one in the starting indexes that makes it test a known end, one in the loop condition, and one in the direction it
moves after a test. Find them with the tests and fix them.

```python
def bisect_first_bad(commits, is_bad):
    good, bad = 0, len(commits)
    tested = []
    while bad - good >= 1:
        middle = (good + bad) // 2
        tested.append(commits[middle])
        if is_bad(commits[middle]):
            good = middle
        else:
            bad = middle
    return commits[bad], tested
```

The tests count the calls of `is_bad` and stop with an error after 50 calls, so a loop that never ends fails
quickly instead of hanging.

**Example**

```python
releases = [f"Release {n}" for n in range(1, 17)]
bisect_first_bad(releases, lambda c: int(c.split()[1]) >= 11)
# ("Release 11", ["Release 8", "Release 12", "Release 10", "Release 11"])
bisect_first_bad(["good", "bad"], lambda c: c == "bad")
# ("bad", [])      nothing left to test: the two ends are neighbours
```
