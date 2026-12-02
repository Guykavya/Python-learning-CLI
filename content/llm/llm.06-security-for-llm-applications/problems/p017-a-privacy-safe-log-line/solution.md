## Approach

Decide what a log is **for** and keep only that. Operations needs to correlate (a stable pseudonym), to size (lengths), to see what the assistant did (tool names) and to see what the defences decided. None of that needs the words. The pseudonym uses **HMAC with a secret key** so that it is stable but cannot be reversed by hashing a list of known user ids; the key is a parameter, never read from the environment inside the function, so tests (and key rotation) stay simple.

## Code

```python
def log_record(request, reply, key):
    user = hmac.new(key, request["user_id"].encode("utf-8"), hashlib.sha256).hexdigest()[:16]
    return {
        "request_id": request["id"],
        "user": user,
        "request_chars": len(redact(request["text"])),
        "reply_chars": len(redact(reply["text"])),
        "tools": [call["name"] for call in reply.get("tool_calls") or []],
        "decision": reply["decision"],
    }
```

## Cost

Linear in the size of the two texts (for the redaction); the HMAC is constant time for a short id.

## Another way

For debugging a single incident you sometimes need the real text. Keep it in a **separate, access-controlled, short-retention** store keyed by the request id, never in the general logs, and delete it on schedule (section 6.4). Pseudonymisation is not anonymisation: with the key, or with enough side information, a pseudonym can be linked back, so treat the key as a secret and rotate it.
