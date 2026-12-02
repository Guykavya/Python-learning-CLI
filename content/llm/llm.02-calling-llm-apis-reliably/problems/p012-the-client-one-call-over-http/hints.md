## Hint 1

Three outcomes of `http.post`: an exception from httpx (no answer), a success status (parse carefully), an error status (classify). Write one block for each. Which exceptions can `resp.json()` and the dictionary lookups raise when the body is wrong?

## Hint 2

```text
try: resp = http.post(..., json=body, headers={"x-api-key": key}, timeout=timeout)
except httpx.TimeoutException: raise RequestTimeout;  except httpx.TransportError: raise ServerError
if resp.is_success: try: parse -> Completion  except (ValueError, KeyError, TypeError): raise MalformedResponse
else: message from body or f"HTTP {status}"; retry_after float or None; raise classify_status(...)
```
