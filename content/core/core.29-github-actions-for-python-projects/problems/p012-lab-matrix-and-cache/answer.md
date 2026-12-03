**1. The jobs.** The product is 2 x 2 = 4 combinations; the exclude entry `{os: windows-latest, python: "3.11"}` matches
one of them, so **3 jobs** run: Ubuntu with 3.11, Ubuntu with 3.13 and Windows with 3.13. In order of the product:

```python
expand_matrix({"os": ["ubuntu-latest", "windows-latest"], "python": ["3.11", "3.13"]},
              exclude=[{"os": "windows-latest", "python": "3.11"}])
# [{'os': 'ubuntu-latest', 'python': '3.11'}, {'os': 'ubuntu-latest', 'python': '3.13'},
#  {'os': 'windows-latest', 'python': '3.13'}]
```

**2. Billed minutes (example numbers).** Each job of 70 seconds is rounded up to 2 minutes. Two Linux jobs: 2 x 2 x 1 = 4.
One Windows job: 1 x 2 x 2 = 4. Total **8** example minutes. Without the Windows job: **4**. (Example multipliers; the real ones
are on GitHub's billing page.)

**3. `fail-fast: false` and the quotes.** By default (`fail-fast: true`) the first failing job cancels the other running
jobs of the matrix, which hides whether the other cells fail too; with `false` every cell finishes, so you see all the red
cells. The version is quoted because YAML would read an unquoted `3.10` as the number 3.1 (an unquoted `3.13` happens to
survive, but the habit protects `3.10`).

**4. The run page.** It lists three jobs, named after the matrix values (the exact label format depends on GitHub's
current page). A fourth job, for Windows and 3.11, does not exist because of the exclude.

**5. Your table.** The numbers are **yours** and are not in this answer on purpose. The pattern you should find is this: in the
run where the cache key is **new**, `setup-uv` finds no cache and `uv sync` has to download and install every package; in
the second run with the **same key** the cache is restored, so the step that installs the dependencies is the one that
gets faster, while the `uv run pytest` step takes about as long as before (the tests did not change). The first run also
saves the cache at the end of the job. (If your project has few dependencies the saving is small, and the first Windows run
may differ for reasons of its own; write down what you really saw, even if it is not the textbook pattern.)

**6. A changed lock file.** After `uv add` the file `uv.lock` has a different content, so the **key** (which contains the hash
of the lock file) is different, the old cache is not used, and that run is slow again, like the first one. This is the
purpose of putting a fingerprint of the lock file into the key (problem p005).

**Self-check list.** You are done when all of these are true:

- [ ] You listed exactly 3 jobs and can say which combination the exclude removed
- [ ] You computed the example totals (8, and 4 without the Windows job) with `billed_minutes`, and labelled them as example numbers
- [ ] (online) the run page shows the same 3 jobs, and you wrote their names
- [ ] (online) your table has durations from **your own** runs (with the date), none copied from anywhere
- [ ] (online) you named the job or step that got faster and explained it with the cache key
- [ ] (online) you saw the cache step behave differently after the lock file changed
- [ ] You pushed only to your own throwaway repository, and no token or secret is in any file or in `answer.md`

**Checklist: your answer should mention**
- [ ] ★ The matrix makes 3 jobs (2 x 2 minus the excluded Windows 3.11), and the billed total uses round-up per job and the multiplier (example: 8, and 4 without Windows)
- [ ] ★ A table of **your own** measured durations (first run and second run), not numbers from a book or a web page
- [ ] The faster part is the dependency installation (`uv sync`), because the second run restores the cache saved by the first
- [ ] The cache key contains the hash of `uv.lock`: a changed lock file gives a new key, so the next run is slow again
- [ ] `fail-fast: false` lets every cell finish, and versions are quoted so that `3.10` is not read as 3.1

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
