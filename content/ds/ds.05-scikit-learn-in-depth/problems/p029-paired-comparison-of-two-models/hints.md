## Hint 1

First make one list: the difference of the two scores on each fold. Everything else is a statistic of that single list.

## Hint 2

```text
d = [a - b for each fold];  n = len(d);  mean = sum(d)/n
std = sqrt(sum((x - mean)^2) / (n - 1))
t = mean / (std / sqrt(n))        # special cases when std == 0
```
