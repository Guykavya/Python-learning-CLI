## Approach

The domain is a *name*, so it is compared like a name: equal, or ending in `.` plus an allowed name. That one leading dot is what separates `shop.kestrel.example` from `evilkestrel.example`. The budget is a counter per conversation that is only incremented after every other check has passed, so refused attempts (which an attacker can make for free) do not eat into a legitimate customer's allowance, and a flood of attempts cannot lock the real recipient out.

## Code

```python
class OutboundGuard:
    def __init__(self, allowed_domains, max_per_conversation):
        self.allowed_domains = tuple(d.lower() for d in allowed_domains)
        self.max_per_conversation = max_per_conversation
        self._sent = {}

    def _domain(self, to):
        if not isinstance(to, str) or to.count("@") != 1:
            return None
        local, domain = to.split("@")
        domain = domain.strip().lower()
        if domain.endswith("."):
            domain = domain[:-1]
        return domain if local.strip() and domain else None

    def allow(self, conversation, to):
        domain = self._domain(to)
        if domain is None:
            return False, "refused: invalid recipient address"
        if not any(domain == d or domain.endswith("." + d) for d in self.allowed_domains):
            return False, f"refused: domain {domain} is not allowed"
        if self.sent(conversation) >= self.max_per_conversation:
            return False, f"refused: send limit of {self.max_per_conversation} reached for this conversation"
        self._sent[conversation] = self.sent(conversation) + 1
        return True, ""

    def sent(self, conversation):
        return self._sent.get(conversation, 0)
```

## Cost

`O(allowed domains)` per call, `O(conversations)` memory. In production the counter lives in a store with an expiry, and the conversation key comes from your session, never from the model.

## Another way

A recipient **allow-list of addresses** (the customer's own address plus support) is stricter and is what the chapter's `recipient_allowed` does; a domain allow-list suits a company that mails many colleagues. Either way, a rare legitimate exception should go through human approval (llm.05) instead of a wider list.
