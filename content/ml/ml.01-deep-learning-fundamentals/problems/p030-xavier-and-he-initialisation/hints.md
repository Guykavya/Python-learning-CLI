## Hint 1

`rng.normal(loc, scale, size)`: is `scale` a variance or a standard deviation? The table gives you both columns for a reason.

## Hint 2

```text
std = {"he": sqrt(2/fan_in), "xavier": sqrt(2/(fan_in+fan_out)), "small": 0.01}[rule]   (unknown rule -> ValueError)
return rng.normal(0, std, (fan_in, fan_out))
```
