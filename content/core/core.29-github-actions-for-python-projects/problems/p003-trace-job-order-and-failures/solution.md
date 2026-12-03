## Approach

Work out the levels, then apply the rule job by job. The rule is "blocked unless always, else failure if in FAILS, else
success", and it only looks at the **results of the needed jobs**, one level back.

```text
level 1: docs, lint     no needs                                    -> success, success
level 2: test           needs lint (success): not blocked, in FAILS -> failure
level 3: build          needs test (failure): blocked, not ALWAYS   -> skipped
level 4: cleanup        needs build (skipped): blocked, but ALWAYS  -> success
level 5: deploy         needs cleanup (success): not blocked        -> success
```

The two summary lines: only `test` has the result `failure`; only `build` was skipped.

## Code

Nothing to write for a trace. The output below comes from really running the program (you can run it afterwards).

```text
level 1: docs -> success
level 1: lint -> success
level 2: test -> failure
level 3: build -> skipped
level 4: cleanup -> success
level 5: deploy -> success
failed: ['test']
skipped: 1
```

## Complexity

O(jobs x needs) per level.

## Another way

On GitHub the same idea is a graph on the run page: grey boxes are skipped jobs. A job with `if: always()` shows green
even after a red job, which is useful for cleanup and dangerous for deployments: `deploy` here runs after a
failed test because it needs only `cleanup`. The safer design is `deploy` needing `build` too, or an `if:` on the
success of the tests.
