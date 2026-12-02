# Retry once, then fall back

Chapter section 2.3. The provider will be slow, will fail, and will sometimes disappear for an hour. `ReliableBackend` wraps a backend with three defences: a **retry** with a growing wait for transient errors, a **circuit breaker** that stops calling a provider that keeps failing, and a **fallback** model that serves while the breaker is open. Falling back is a quality and cost decision, so the service must be able to tell which model answered.

`starter.py` gives you the class skeleton and the error class `BackendError`. Write `breaker_state` and `complete`.

```python
ReliableBackend(primary, fallback, clock, *, max_attempts=2, base_delay=0.2, failure_threshold=3, reset_after_s=30.0)
rb.complete(system, user, max_tokens=300, timeout=None)     # returns the Completion of whichever backend answered
rb.served_by                                                # "primary" or "fallback" (None before the first call)
rb.breaker_state                                            # "closed", "open" or "half-open"
```

## The backends you will be given

The tests pass real-looking fakes (the chapter's `FakeBackend`). You only use their interface; they never touch the real clock, they advance a `VirtualClock`:

```python
backend.complete(system, user, max_tokens=300, timeout=None) -> Completion   # .text .input_tokens .output_tokens .latency_s .model_id .cost
                                                                             # raises an error with .message .status and .retryable
clock.time() -> float                                                        # virtual seconds
clock.sleep(seconds)                                                         # moves the virtual clock; this is how you "wait"
```

A failed call of the fake takes 0.05 virtual seconds. The errors the fake raises (`BackendError`, and `BackendTimeout` which is a retryable `BackendError` with status 504) have a `retryable` attribute. **You cannot import them** (only `solution.py` is in your folder), so catch `Exception` and treat as a provider error any exception that has a `retryable` attribute. An exception without one is a bug in someone's code: let it propagate.

## Rules

**Retry.** Try the primary up to `max_attempts` times. After a failed attempt that is **retryable**, and that is not the last attempt, wait `base_delay * 2 ** (attempt - 1)` virtual seconds with `clock.sleep` (0.2 s, then 0.4 s, ...; no random jitter, so that the tests are exact) and try again. A **non-retryable** error is never retried (it will fail again): go straight on to the fallback. Do not wait after the last attempt.

**Breaker.** Every failed attempt adds 1 to `failures`; a success sets `failures` to 0 and closes the breaker. When `failures` reaches `failure_threshold`, the breaker **opens**: set `opened_at` to `clock.time()`. State:

| state | when | what a call does |
|---|---|---|
| `closed` | `opened_at` is None | normal: retries as above |
| `open` | less than `reset_after_s` since `opened_at` | the primary is **not called at all**: straight to the fallback. If the breaker opens during a call, stop retrying at once |
| `half-open` | `reset_after_s` or more since `opened_at` | **one** trial attempt (no retries). A failed trial opens the breaker again with a **new** `opened_at`; a success closes it |

**Fallback.** When the primary is not used or has failed for good, call `fallback.complete(...)` with the same arguments and set `served_by = "fallback"`; an answer from the primary sets `served_by = "primary"`. With no fallback (`None`), raise `BackendError("no provider available", 503)` (the class in the starter).

## Example

```python
rb = ReliableBackend(primary, fallback, clock)        # defaults: 2 attempts, 0.2 s base delay, threshold 3, 30 s reset
primary.fail_next = 1                                 # the next call fails once
out = rb.complete(SYSTEM, USER)                       # attempt 1 fails (0.05 s), wait 0.2 s, attempt 2 answers
rb.served_by                                          # "primary", and the user never knew
```
