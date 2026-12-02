## Approach

The three bugs are three of the four hazards in the chapter's table of cache and service failures, each one a **missing line**, not a wrong algorithm, which is why they survive code review: the code reads as complete.

1. **The key forgot the model.** `cache_key` accepted `model_id` but never put it in the key. Everything else was correct, so the service worked until the day the model changed. The key must hold everything that can change the answer.
2. **A degraded answer was stored.** During the outage the fallback model answered, and the answer was cached under the key of the *primary* model (the key says "the primary answers this"). When the provider came back the cache kept serving the weaker answer until its TTL ran out: the cache outlived the outage. A degraded answer may be *served*, never *stored*.
3. **The error was written for a developer.** `str(exc)` is the provider's message, meant for a log. A user should get a stable code and a generic message, and **a request id** so that a report can be matched to the log line where the real error was recorded (the chapter's `/ask` does exactly this with its `ServiceError` handler).

## Code

```python
# bug 1
parts = [scope, model_id, prompt_version, index_version, normalise_question(question)]

# bug 2
if not result["fallback"]:
    cache.put(key, result)

# bug 3
code = "timeout" if exc.status == 504 else "provider_unavailable"
return JSONResponse(status_code=exc.status, content={"error": code, "message": "the language model is not available right now",
                                                     "request_id": request.state.request_id})
```

## Cost

Each fix is `O(1)` per request. The review lesson is the process: write **one test per incident**, named after it (`test_bug_2_...`), so that a later refactor which reopens the hole is caught by the build.

## Another way

For bug 2, do not decide in the handler: let the backend wrapper return a flag (as `used_fallback` does) and put the "cacheable?" decision in one function used by every route. For bug 3, register one exception handler for all provider errors (the chapter's `@app.exception_handler(ServiceError)`) instead of building the response in each route, so no route can forget the request id. For bug 1, add a unit test that changes each part of the key in turn (the problem p004 does that).
