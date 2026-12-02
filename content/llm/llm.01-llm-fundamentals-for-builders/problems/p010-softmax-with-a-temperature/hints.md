## Hint 1

Start from the formula and try it on scores `1000` and `999`: what does `exp(1000)` do? What can you subtract from every score without changing the probabilities? Treat `temperature == 0` as a separate case: dividing by zero is not what you want.

## Hint 2

```text
m = max(scores);  exps = exp((s - m) / T);  p = exps / sum(exps)
T == 0: probability 1/len(winners) for the tokens whose score equals m, 0 for the others
```
