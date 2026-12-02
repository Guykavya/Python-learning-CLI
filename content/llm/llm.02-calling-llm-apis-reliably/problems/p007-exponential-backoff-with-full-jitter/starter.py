def backoff_delay(attempt, policy, rng, retry_after=None):
    return policy.base_delay * 2 ** (attempt - 1)
