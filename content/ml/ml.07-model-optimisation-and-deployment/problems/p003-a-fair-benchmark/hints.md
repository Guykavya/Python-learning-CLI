## Hint 1

Which two things must happen before the first timed call, and what must **not** happen to the clock during them?

## Hint 2

Per timed call: read the clock, call `fn(x)`, read the clock again, convert the difference to milliseconds, append. Why sort the list
before choosing the percentiles?

## Hint 3

```text
for _ in range(warmup): fn(x)
times = []
for _ in range(repeat):
    t0 = clock(); fn(x); times.append((clock() - t0) * 1000)
times.sort()
return mean, times[n // 2], times[int(n * 0.95)]
```
