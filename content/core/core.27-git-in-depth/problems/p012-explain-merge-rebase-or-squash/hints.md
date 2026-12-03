## Hint 1

For each situation ask two questions. Does anyone **else** already have these commits? And does the tool create
new commit ids, or leave the existing commits as they are? A tool that creates new ids is fine on private work and
a problem on shared work. For situation 3, think about what `git log --first-parent main` shows after each way of
landing a pull request.

## Hint 2

```
private + messy        -> rebase -i: fixup/squash the small commits, replay onto new main (new ids, fine: nobody has them)
shared branch          -> merge main into it: one new merge commit, old ids untouched
rewrite shared commits -> teammates: old ids vs new copies = duplicates, re-solved conflicts
                          server: force-push replaces the branch, unfetched commits vanish
one line per PR        -> squash merge (or merge commits with --first-parent)
undo on shared branch  -> git revert (adds the opposite change)
```
