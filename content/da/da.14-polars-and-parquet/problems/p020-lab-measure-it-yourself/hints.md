## Hint 1

Before you run anything, guess the order of the nine lines from fastest to slowest and say why. Then run the script and see which guess was wrong. Why does the script take the best of three runs and not the average?

## Hint 2

```text
for each gap:   ratio = slower_time / faster_time          (use YOUR printed numbers)
sentence:       "<faster> is about <ratio> times faster than <slower> because <layout reason>"
reasons to pick from: typed binary columns, compression, column pruning,
                      parallel parsing, lazy projection/predicate pushdown
```
