## Hint 1

Simulate many null experiments (running sums of standard normals). For each, ask: what is the smallest constant `c` for which this experiment would **never** cross `c · sqrt(K/k)`? Then `c` must be large enough that only `α` of the experiments cross.

## Hint 2

```text
k = 1..K;  S = normal(sims, K).cumsum(1);  Z = |S| / sqrt(k)
stat = max over k of ( Z_k * sqrt(k/K) )          one number per simulated experiment
c = quantile(stat, 1 - alpha);   return c * sqrt(K/k)
```
