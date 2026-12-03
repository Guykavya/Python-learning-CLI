# Lab: matrix and cache

**Goal.** Add a Python matrix and a cache to the workflow of the previous lab, measure **your own** run durations, and say
which job got faster and why.

This is a **lab**: it needs real runs on GitHub, so no automatic test can check it. It is **optional**, and it builds on
lab p011 (your own throwaway repository `ci-lab`, which you created yourself; nothing in this course creates or pushes
anything for you). **Offline version:** do steps 1 to 3 on paper or in a Python shell and skip the runs.

**Never copy durations from anywhere** (not from this chapter, not from a blog, not from another person's run). Durations
depend on the day, the runner and the size of your project. The only numbers that belong in your answer are the ones you
read from **your own** run pages. This course gives none.

**Source.** The workflow file of lab p011, changed so that the single `check` job becomes a `test` job over a matrix, and
the cache is on (it already is, with `enable-cache: true`; here you will compare a run **with** and **without** it):

```yaml
name: CI

on:
  push:
    branches: [main]
  pull_request:
  workflow_dispatch:

permissions:
  contents: read

jobs:
  test:
    runs-on: ${{ matrix.os }}
    strategy:
      fail-fast: false
      matrix:
        os: [ubuntu-latest, windows-latest]
        python: ["3.11", "3.13"]
        exclude:
          - os: windows-latest
            python: "3.11"
    steps:
      - uses: actions/checkout@v5
      - uses: astral-sh/setup-uv@v6
        with:
          enable-cache: true
          python-version: ${{ matrix.python }}
      - run: uv sync --locked
      - run: uv run pytest -q
```

**Task.**

1. **Count by hand** how many jobs this matrix makes (the rule is section 3.1). Check your count with the function of
   problem p001: `expand_matrix({"os": [...], "python": [...]}, exclude=[...])`. Write the list of the jobs.
2. With the example multipliers of problem p010 (Linux 1, Windows 2; **example numbers, not real prices**) and an
   example duration of 70 seconds per job, compute the billed minutes of one run with `billed_minutes`. Then compute it
   again with the Windows job removed.
3. Say what `fail-fast: false` changes, and why `python: ["3.11", "3.13"]` is written with quotes.
4. **Online version.** Push the workflow. On the Actions page open the run and read the job list: does it show exactly the
   jobs you listed in step 1? Write the names.
5. **The cache.** Look at the log of the `setup-uv` step in the **first** run on a new cache key and in a **second** run of
   the same commit (the "Re-run all jobs" button), or in the next push that does not change `uv.lock`. Find the line where the
   action says whether it found a cache (read the log; the wording depends on the version). Then record **in your own table**,
   for the Linux job with Python 3.13: the duration of the first run, the duration of the second run, and the duration of
   the step `uv sync --locked` in each (from the step list, which shows a time next to each step).
6. Change something that changes the cache key (add a dependency with `uv add --dev <package>` and push, so that `uv.lock`
   changes). Which run is slow again, and why?

**What to write in `answer.md`.** (1) The jobs of the matrix (steps 1 and 2) and the two billed totals, (2) your **own**
table of durations (first run, second run, and the `uv sync` step), with the date, (3) **which job or step got faster** and
one sentence that explains it with the word *key*, and (4) one sentence about step 6. In the offline version write (1) and
what you expect to see, saying that you did not measure.
