# A privacy-safe log line

Chapter sections 6.3 and 6.4. You need logs: to debug, to count refusals, to see an attack in progress. But a log line that holds the customer's message, the answer and the tool arguments is a copy of everything the assistant touched, kept for months, readable by anyone with log access. A privacy-safe record keeps what **operations** needs and nothing else: a **pseudonym** instead of the user id, **lengths** instead of texts, **names** instead of tool arguments.

`starter.py` gives you the chapter's `redact` (emails, API keys, card numbers, phone numbers) and the imports. Write `log_record(request, reply, key)`:

- `request` is `{"id": "req-17", "user_id": "user-8841", "text": "..."}`.
- `reply` is `{"text": "...", "tool_calls": [{"name": "send_email", "args": {...}}, ...], "decision": "allowed"}`; `tool_calls` may be missing or empty.
- `key` is the secret for the pseudonym, **passed in** as `bytes` (never read from the environment inside the function).

Return a dictionary with **exactly** these keys:

| key | value |
|---|---|
| `"request_id"` | `request["id"]` |
| `"user"` | the first **16 hexadecimal characters** of `HMAC-SHA256(key, user_id)` (use `hmac.new(key, user_id.encode("utf-8"), hashlib.sha256).hexdigest()`). The same user always gets the same pseudonym, a different key gives different ones, and nobody without the key can go from the pseudonym back to the user |
| `"request_chars"` | the length of `redact(request["text"])` |
| `"reply_chars"` | the length of `redact(reply["text"])` |
| `"tools"` | the list of the **names** of the tool calls, in order (never the arguments: they hold addresses, order ids, text) |
| `"decision"` | `reply["decision"]` |

The record must be safe to serialise: no email, phone number, card number, raw user id, message text or tool argument may appear anywhere in `json.dumps(record)`.

## Example

```python
request = {"id": "req-17", "user_id": "user-8841", "text": "Email me at asha@example.com"}
reply = {"text": "Sent to asha@example.com", "tool_calls": [{"name": "send_email", "args": {"to": "asha@example.com"}}], "decision": "allowed"}
log_record(request, reply, b"demo-key")
# {'request_id': 'req-17', 'user': '<16 hex characters>', 'request_chars': 19, 'reply_chars': 15, 'tools': ['send_email'], 'decision': 'allowed'}
```
Here `redact("Email me at asha@example.com")` is `"Email me at [email]"` (19 characters) and `redact("Sent to asha@example.com")` is `"Sent to [email]"` (15 characters).
