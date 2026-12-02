# Fix the service

Chapter sections 3.4, 5.1 and 5.3. This problem is the module's `fix` assessment.

`starter.py` is a small FastAPI service, `create_app(rag, router, cache, *, prompt_version="p1", index_version="idx-1")`, with one route, `POST /ask`: it validates the request, chooses a model through the router, looks in the **response cache**, retrieves sources, calls the model, caches the answer and returns it with a request id. It runs, and the happy path works. A review after an incident found **three bugs**:

1. *"We switched users to a new model version, and for an hour they still got the answers of the old one."*
2. *"The provider was down for ten minutes and the service answered from the cheaper fallback model, as designed. Twenty minutes after the provider recovered, users were still getting the fallback's weaker answers."*
3. *"When every model was down, the error page showed the provider's own error text, and the user's bug report had no id we could search for."*

Find and fix the three bugs. **Change as little as possible**: do not rewrite the service. The intended behaviour is the chapter's:

- the cache key contains the question (normalised), the scope, the **model id**, the prompt version and the index version: changing any of them must change the key;
- an answer produced by the **fallback** model (`backend.used_fallback` is true after the call) is returned to the user, with `"fallback": true` in the body, but **never stored** in the cache;
- a failed model call returns the status of the failure (`503`, or `504` for a timeout) with a JSON body `{"error": "provider_unavailable" (or "timeout" for a 504), "message": "the language model is not available right now", "request_id": <the id of this request>}`. The provider's own error text is **never** shown to the user. The `X-Request-ID` header is already there.

## The objects you are given

The tests build the pieces from the chapter and pass them in, so your code only uses their interface:

```python
rag.retrieve(question) -> list of chunk indexes      # best first
rag.chunks[i].title, rag.chunks[i].text              # a source
router.backend_for(user_id) -> (backend, model_id)   # the model id the router chose for this user, and an object to call
backend.complete(system, user, max_tokens, timeout)  # returns an object with .text and .model_id; raises an error with .status (503 or 504)
backend.used_fallback                                # True after a call that the fallback model answered
cache.get(key) -> value or None;  cache.put(key, value);  len(cache)
```

Before the review the model switch was done with `router.start_canary(new_model_id, 100)`, and `router.rollback()` puts the old one back.

## Example

```python
client = TestClient(create_app(rag, router, cache))
client.post("/ask", json={"question": "How long do I have to return an unused item?", "user_id": "ana"}).json()["model"]     # the stable model
router.start_canary(NEW_MODEL, 100)
client.post("/ask", json={...same...}).json()["model"]      # should be NEW_MODEL, the buggy service says the old model (a cache hit)
```
