## Hint 1

Remember the start time. Two checks use it: one **before** an attempt (is there any time left? how long may this attempt take?), one **before** a wait (would sleeping push us past the deadline?).

## Hint 2

```text
remaining = deadline - (now - started); if remaining <= 0: raise DeadlineExceeded
return send(min(request_timeout, remaining))
on retryable failure: delay = backoff(...); if now - started + delay >= deadline: raise DeadlineExceeded; else sleep(delay)
```
