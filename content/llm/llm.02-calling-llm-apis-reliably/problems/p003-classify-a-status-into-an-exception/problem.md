# Classify a status into an exception

Chapter section 3.1. The retry loop, the fallback chain and the API all branch on **exception types**, not on numbers. `starter.py` already contains the chapter's class hierarchy (do not change it). Write the function that maps an HTTP error to the right class:

`classify_status(status, message, retry_after=None)` returns (does not raise) an instance with `.message == message` and `.status == status`:

| status | class |
|---|---|
| 400 whose message contains `"too long"` (any case) | `ContextLengthError` |
| 400, 413, 422 | `BadRequestError` |
| 401, 403 | `AuthError` |
| 404 | `NotFoundError` |
| 408 | `RequestTimeout` |
| 429 | `RateLimitError`, carrying `retry_after` |
| 500 and above | `ServerError`, carrying `retry_after` |
| any other status | `BadRequestError` (treat it as our fault) |

## Example

```text
classify_status(429, "slow down", 2.0)  ->  RateLimitError("slow down"), .status 429, .retry_after 2.0, .retryable True
```
