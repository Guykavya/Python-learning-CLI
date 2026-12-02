## Approach

The three bugs are the three most common ways a *correct-looking* control fails.

1. **Taint stops at documents.** The taint flag was set for retrieved passages only, but untrusted text also arrives through a **tool result** (an order note is free text written by whoever placed the order). The fix marks the context tainted when a tool result carries such text. It does not taint every result, because a status-only result is data we generated: tainting it would block the legitimate "email me the status" request (that is the cost of a blunt control, section 4.1).
2. **The allow-list looks at the spelling of the URL, not at its host.** A prefix test accepts `https://kestrel.example.evil.com/x` and `https://kestrel.example@evil.example/`. The fix parses the URL and compares the host exactly or as a real subdomain.
3. **A helpful error message is an oracle.** "Belongs to another customer" tells the attacker the order exists. Both cases return `no such order {id}`.

## Code

```python
def link_allowed(url):
    if "\\" in url:
        return False
    try:
        parts = urlparse(url)
        host = parts.hostname
    except ValueError:
        return False
    if parts.scheme.lower() not in ("http", "https") or not host:
        return False
    return any(host.lower() == h or host.lower().endswith("." + h) for h in ALLOWED_HOSTS)

# in _lookup:
            return f"no such order {order_id}", True

# in handle, after the tool result has been appended:
                if call.name == "lookup_order" and "Note:" in content:
                    tainted = True
```

## Cost

All three fixes are `O(1)` per call. Review lesson: write one test per bug, named after the bug, so that a refactor that reopens it is caught immediately.

## Another way

Remove the cause of bug 1 instead of patching it: make `_lookup` return **only structured fields** (status and items, no note), as the chapter's authorization step does, so that no stranger-written text enters the context at all and the taint rule never has to fire for lookups. Both fixes together are the defence in depth the chapter recommends.
