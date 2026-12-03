## Hint 1

Look at one job first: 61 seconds should count as 2 minutes, 60 as 1, 59 as 1 and 0 as 0. Which function of the `math`
module always rounds **up**? What happens if you round the **total** instead of each job (try the example by hand with
two jobs of 30 seconds)? Then deal with the three errors the statement lists, before you do any arithmetic.

## Hint 2

```
total = 0
for runner, seconds in jobs:
    if seconds < 0: raise ValueError
    total += math.ceil(seconds / 60) * multipliers[runner]       # a missing runner raises KeyError by itself
return total
```
