## Hint 1

Each failing test names one bug. For bug 1, read `cache_key` slowly: the function receives `model_id` as an argument. Is it used? For bug 2, find the one line that writes to the cache. Under what condition should it run? For bug 3, look at what the `except` branch returns: whose words are in the body?

## Hint 2

Bug 1: the `parts` list inside `cache_key` has four elements, and the model id is not one of them. Bug 2: `cache.put(key, result)` runs for every answer, but `result["fallback"]` already tells you where the answer came from. Bug 3: build the body yourself: an error **code** from the status (`504` gives `"timeout"`, anything else `"provider_unavailable"`), a fixed **message**, and `request.state.request_id`; never `str(exc)`.

## Hint 3

```text
bug 1: parts = [scope, model_id, prompt_version, index_version, normalise_question(question)]
bug 2: if not result["fallback"]:  cache.put(key, result)
bug 3: code = "timeout" if exc.status == 504 else "provider_unavailable"
       return JSONResponse(status_code=exc.status,
                           content={"error": code, "message": "the language model is not available right now",
                                    "request_id": request.state.request_id})
```
