## Walk-through

| run | attempt | clock after the attempt | outcome | wait |
|---|---|---|---|---|
| 1 | 1 | 0.25 | RateLimitError (Retry-After 2.0) | max(0.5, 2.0) = 2.00 |
| 1 | 2 | 2.50 | ServerError | 1.00 |
| 1 | 3 | 3.75 | ServerError | 2.00 |
| 1 | 4 | 6.00 | ok 'hi' | |
| 2 | 1 | 0.25 | AuthError: not retryable, stop | |
| 3 | 1, 2, 3 | 0.25, 1.00, 2.25 | ServerError ×3; after the 3rd: gave up | 0.50, 1.00 |

Run 1 took 6.00 s: 1.00 s of attempts and 5.00 s of waiting.

## The lesson

The provider's `Retry-After` dominated the first wait; the exponential ceiling decided the others. A permanent error stops at once regardless of the attempt budget, and when the budget is used up no final wait is wasted. With real jitter each wait would be a random value up to the ceiling (but never below Retry-After).
