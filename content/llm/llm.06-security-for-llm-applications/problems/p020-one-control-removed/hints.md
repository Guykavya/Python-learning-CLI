## Hint 1

`summarise` has three parts: one line per stack (the first loop), then four summary lines. For each stack, `won` is the list of attacks that succeeded: put an `X` in the cell of each attack that is in that list and a dot in the others, in the order of `ATTACKS`.

## Hint 2

```text
per_attack:  for each attack, in how many stacks was it in the `won` list?   D8 appears in one list, D9 in one, D10 in one, P7 in one, T1 in none
essential:   stack names that start with "-" and have a non-empty `won`, with the "-" cut off, in the order of RESULTS
worst:       min(results, key=...) picks the stack with the fewest benign tasks passed
the percentage is benign / 10 formatted with :.0%
```
