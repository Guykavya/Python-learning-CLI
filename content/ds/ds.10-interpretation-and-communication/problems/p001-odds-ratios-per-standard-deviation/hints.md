## Hint 1

What is the odds ratio for a change of one **unit**? How many units is one standard deviation of column `j`? Which function on a NumPy array gives the standard deviation of every column at once (and which `ddof`)?

## Hint 2

```text
sd = std of each column (ddof = 0);   w = model.coef_[0]
for each j:  odds_ratio = exp(w[j] * sd[j])
```
