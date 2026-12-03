# Billable minutes

Hosted runners are billed in **minutes**, with two rules (chapter section 7.3): each **job** is rounded **up** to whole
minutes, and the minutes are multiplied by a **multiplier** that depends on the runner. Write

```python
billed_minutes(jobs, multipliers)
```

- `jobs` is a list of pairs `(runner, seconds)`, one pair per job (a matrix of 6 jobs is 6 pairs); `seconds` may be a float.
- `multipliers` is a dict `{runner: whole number}`.
- For each job: `ceil(seconds / 60)` whole minutes, then times the multiplier of its runner. **0 seconds counts as 0
  minutes** (a job that took 1 second counts as 1 minute; 60 seconds is exactly 1; 61 is 2).
- Return the **total as an `int`**.
- A runner that is not in `multipliers`: raise `KeyError` (do not guess a multiplier). Negative seconds: raise
  `ValueError`. An empty list of jobs gives `0`.

**Important.** Every multiplier and every number of seconds in this problem and its tests is an **example number for
practice**. They are **not** the real prices or the real multipliers of GitHub (those are on its billing page and
change). Do not plan a budget with them.

**Example** (example multipliers: Linux 1, Windows 2)

```python
multipliers = {"linux": 1, "windows": 2}
billed_minutes([("linux", 61), ("linux", 59), ("windows", 61)], multipliers)    # 7   (2 + 1 + 2 x 2)
billed_minutes([("linux", 0)], multipliers)                                      # 0
billed_minutes([("windows", 70)] * 3 + [("linux", 70)] * 3, multipliers)        # 18  (3 x 2 x 2 + 3 x 2 x 1)
```
