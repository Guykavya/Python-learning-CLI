# Recipients and budgets for outbound actions

Chapter section 5.3. Two rules close most of what an email tool can do to you, and neither tries to recognise an attack: only **allowed domains** may receive mail, and a **budget** caps how many messages one conversation may send.

Write a class `OutboundGuard(allowed_domains, max_per_conversation)` with two methods:

- `allow(conversation, to)` returns `(True, "")` and **counts the send** against `conversation` when the message may go out, or `(False, reason)` and counts **nothing** when it may not.
- `sent(conversation)` returns how many sends were allowed so far in that conversation (`0` for an unknown conversation).

Rules for `allow`, checked in this order:

1. **The recipient's domain must be allowed.** `to` must be a string with exactly one `@`, a non-empty part before it and a non-empty domain after it. Take the domain, strip spaces, lower-case it and remove one trailing `.`. It is allowed when it is **equal to** an allowed domain or **a real subdomain** of one (`shop.kestrel.example` is a subdomain of `kestrel.example`). Otherwise refuse; the reason must contain the word `domain` and the domain that was refused (as you normalised it); for a malformed address it must contain `invalid`.
2. **The budget.** If the conversation has already sent `max_per_conversation` messages, refuse; the reason must contain the word `limit`.

Each conversation has its own counter.

Matching on the raw string is the classic bug: `to.endswith("kestrel.example")` accepts `ana@evil-kestrel.example`, and `"kestrel.example" in to` accepts `ana@kestrel.example.evil.com`. Compare the **domain** and compare it **exactly or as a subdomain**.

## Example

```python
g = OutboundGuard(("kestrel.example",), 2)
g.allow("chat-1", "ana@kestrel.example")          # (True, '')
g.allow("chat-1", "ana@evil-kestrel.example")     # (False, 'refused: domain evil-kestrel.example is not allowed')
g.allow("chat-1", "bob@shop.kestrel.example")     # (True, '')
g.allow("chat-1", "bob@kestrel.example")          # (False, 'refused: send limit of 2 reached for this conversation')
g.sent("chat-1")                                   # 2
g.allow("chat-2", "bob@kestrel.example")          # (True, '')   another conversation has its own budget
```
