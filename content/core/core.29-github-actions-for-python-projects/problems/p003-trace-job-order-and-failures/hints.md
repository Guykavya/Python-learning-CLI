## Hint 1

First find the **levels**: which jobs need nothing, which need only jobs of level 1, and so on. Then go level by level
and answer, for every job in sorted order, three questions in this order: is it blocked (did a needed job not
succeed)? If blocked, is it in `ALWAYS`? Is it in `FAILS`? Remember that a skipped job is not a success.

## Hint 2

```
level 1: jobs with no needs, sorted      -> docs, lint          both success
level 2: test needs lint (success)       -> not blocked; in FAILS -> failure
level 3: build needs lint, test (failure)-> blocked, not in ALWAYS -> skipped
level 4: cleanup needs build (skipped)   -> blocked, but in ALWAYS -> runs -> success
level 5: deploy needs cleanup (success)  -> not blocked -> success
then: the failed jobs, sorted; then how many results are "skipped"
```
