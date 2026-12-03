## Approach

Do the counting with the functions you already wrote (`expand_matrix`, `billed_minutes`): they turn the rules of the
chapter into numbers you can check against the run page. Then measure: run the same commit twice and compare the same step
of the same job, because that is the only comparison in which one thing changed (the cache). Change the lock file to see
that the cache is a **fingerprint**, not a permanent store.

## Code

See `answer.md` for the matrix expansion and the arithmetic. The durations come from your own runs.

## Complexity

Not applicable.

## Another way

Without the `enable-cache` option you can use `actions/cache` with an explicit `key:` built from
`hashFiles('uv.lock')` and a `restore-keys:` list for a fallback to the most recent older cache. Another experiment: remove
`enable-cache` and repeat the two runs, to see the difference with your own eyes. Remember that every extra run costs
billed minutes in a private repository.
