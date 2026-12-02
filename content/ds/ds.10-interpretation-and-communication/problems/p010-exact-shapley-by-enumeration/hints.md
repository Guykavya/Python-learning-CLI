## Hint 1

Start small: for `d = 3` write down the 8 subsets, `v(S)` for each (copy `x`'s values for the features in `S` into every background row, average the predictions), and the weights `|S|!(d−|S|−1)!/d!` (for `d = 3`: 1/3, 1/6, 1/6, 1/3 for sizes 0, 1, 1, 2). Then do the same with loops before you vectorise.

## Hint 2

```text
for each subset S (a bit pattern):  Z = background copy;  Z[:, features in S] = x[features in S];  v[S] = mean(f(Z))
phi[i] = sum over S not containing i of  weight[|S|] * (v[S + {i}] - v[S])
base = v[empty set];  fx = v[all]
```
