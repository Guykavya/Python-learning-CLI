## What a good answer does

It does not just list four things; it shows that each one is a **different kind of mistake with a different fix**. Scope and versions are about the **key**: they decide who may share an entry and when it is still current. Fallback and error answers are about the **decision to store**: they are valid answers to a different situation (an outage), and the cache cannot tell the situation has ended. The TTL is about **time**, and only about time.

A strong answer also gives the *consequence*, not only the rule: a leaked order status (privacy), an incident that lasts hours longer than the outage (reliability), a regression nobody sees because cached answers of the old model keep flowing (quality).

## Where the chapter does it

- `cache_key(question, scope=..., model_id=..., prompt_version=..., index_version=...)` puts four of the facts into the key.
- `Pipeline.ask` has the line `if self.cache is not None and not result["fallback"]: self.cache.put(key, result)`: a fallback answer is never stored under the primary's key.
- The `ServiceError` path never reaches `cache.put` at all: a failure is an exception, not a value.

## Another way

Argue from the question *"what would I have to know to be sure this old answer is still right?"* Each hazard in section 3.4 is one thing you would have to know: who asked, which model, which documents, what was broken at the time, how long ago. A good cache design stores exactly those facts (in the key, or by refusing to store) and no more.
