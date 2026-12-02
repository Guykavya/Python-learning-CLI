## Hint 1

The order of the checks matters: which case must be tested **before** the general 400 branch? Which classes take `retry_after` in their constructor call?

## Hint 2

```text
if status == 400 and "too long" in message.lower(): return ContextLengthError(message, status)
if status in (400, 413, 422): return BadRequestError(message, status)
... 401/403, 404, 408, 429 (with retry_after), >= 500 (with retry_after), else BadRequestError
```
