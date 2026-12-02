## Hint 1

Two numbers: the ceiling (deterministic, from the attempt number and the policy) and the delay (random, below the ceiling). Then one rule about the provider's request. Which `rng` method draws a float in a range?

## Hint 2

```text
ceiling = min(policy.max_delay, policy.base_delay * 2 ** (attempt - 1))
delay = rng.uniform(0.0, ceiling);  return max(delay, retry_after) if retry_after is not None else delay
```
