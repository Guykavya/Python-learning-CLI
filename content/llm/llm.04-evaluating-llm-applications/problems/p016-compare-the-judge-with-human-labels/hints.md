## Hint 1

Filter first: keep the pairs where the judge gave an answer. Everything else (agreement, kappa, the two error counts) is computed on those pairs; the abstain rate on all of them. Which cases leave agreement and kappa undefined?

## Hint 2

```text
used = [(h, j) for h, j in zip(human, judge) if j is not None]
false_pass = judge True and human False;  false_fail = judge False and human True;  kappa = cohens_kappa(human labels, judge labels)
```
