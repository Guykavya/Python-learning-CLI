def backoff_delay(attempt, policy, rng, retry_after=None):
    if attempt < 1:
        raise ValueError("attempt numbers start at 1")
    ceiling = min(policy.max_delay, policy.base_delay * 2 ** (attempt - 1))
    delay = rng.uniform(0.0, ceiling)
    return max(delay, retry_after) if retry_after is not None else delay
