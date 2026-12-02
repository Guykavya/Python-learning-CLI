## Hint 1

Take the row for batch 64. How long does **one request** have to wait for its answer? How many answers does the machine produce per second?
Are these two different questions?

## Hint 2

Think of a bus: it is efficient when full, but the first passenger waits for it to fill. What happens to the waiting when only a few
passengers per hour arrive? And when passengers arrive faster than a single small car can carry them?

## Hint 3

```text
1. latency = time for one request;  throughput = requests per second = batch / time
2. batch 64: each request >= 8 ms, plus the wait for 64 arrivals (long at light traffic)
3. who feels what | light vs heavy traffic | report p95 on the target machine
```
