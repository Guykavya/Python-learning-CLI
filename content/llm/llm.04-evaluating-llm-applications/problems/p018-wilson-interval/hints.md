## Hint 1

Write the formula as three named values: `denom`, `centre`, `half`. Check `n` and `successes` first. Why does the interval for 0 of 10 not start at a negative number, and why does it not end at 0?

## Hint 2

```text
p = k / n;  denom = 1 + z*z/n;  centre = (p + z*z/(2n)) / denom;  half = z * sqrt(p(1-p)/n + z*z/(4n*n)) / denom
return (max(0, centre - half), min(1, centre + half))
```
