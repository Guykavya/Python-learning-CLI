## Hint 1

Keep a small table on paper with one column per pointer (`main`, `feature`, `fix`, `head`) and a list of commits
with their parents. `commit()` always gives the next number and moves **the branch that `head` names**, not every
branch. Before each `merge`, ask two questions in this order: is theirs already behind ours? Is ours behind theirs?

## Hint 2

```
c1 start (main)          c2 menu (main)                feature = c2
head = feature: c3 form <- c2,  c4 validate <- c3        feature = c4
head = main: merge feature: c2 is behind c4      -> Fast-forward, main = c4
fix = c4; head = fix: c5 fix typo <- c4                fix = c5
head = main: c6 footer <- c4                           main = c6
merge fix: neither is behind the other           -> c7 "Merge fix", parents [c6, c5]
merge feature: c4 is behind c7                   -> Already up to date.
first-parent walk from c7: c7, c6, c4, ...  (c5 is a SECOND parent)
```
