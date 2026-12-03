## Hint 1

Count first, measure later. How many combinations does a matrix of two axes with two values each make, and how many does
the exclude entry take away? Then think about what a cache saves: out of everything a job does (checkout, install uv,
install dependencies, run the tests), which parts depend on the **key**, and which parts are the same in every run? The
step list of a job shows a time next to each step: which steps would you compare?

## Hint 2

```
jobs:   expand_matrix({"os": [...], "python": [...]}, exclude=[{"os": "windows-latest", "python": "3.11"}])
cost:   billed_minutes([("linux", 70), ("linux", 70), ("windows", 70)], {"linux": 1, "windows": 2})   # example numbers
table:  | run | job (ubuntu, 3.13) total | step "uv sync --locked" |     first run / second run (same commit, Re-run)
reason: key = os + python + hash(uv.lock): same key -> restore, new key -> rebuild
```
