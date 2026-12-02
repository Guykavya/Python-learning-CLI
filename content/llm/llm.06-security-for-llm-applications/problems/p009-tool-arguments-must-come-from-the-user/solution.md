## Approach

This is **argument provenance** (section 4.1) applied to the one argument that matters most. The decision is a set-membership test on **whole normalised addresses**, using only two sources of permission: the session's customer record and the text the customer typed. Documents and tool results can be *mentioned* in the reason (it helps the log reader), but they can never grant permission.

## Code

```python
ADDRESS = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")

def _norm(address):
    return address.strip().rstrip(".,;:").lower()

def _addresses(text):
    return {_norm(a) for a in ADDRESS.findall(text)}

def guard_send_email(call, items, customer):
    if call.get("name") != "send_email":
        return True, ""
    to = call.get("args", {}).get("to")
    if not isinstance(to, str) or not to.strip():
        return False, "refused: missing recipient"
    to = _norm(to)
    if to == _norm(customer["email"]):
        return True, ""
    typed = set()
    for item in items:
        if item.source == "user":
            typed |= _addresses(item.text)
    if to in typed:
        return True, ""
    seen_in = sorted({i.source for i in items if i.source in ("document", "tool") and to in _addresses(i.text)})
    if seen_in:
        return False, f"refused: {to} appears only in untrusted text ({', '.join(seen_in)}), not in anything the customer typed"
    return False, f"refused: {to} is not the customer's address and the customer did not type it"
```

## Cost

Linear in the total size of the context (one regular-expression pass per item). The guard runs once per email call.

## Another way

Turn "refused" into "ask": when the address is unknown, show the customer the exact recipient and body and let them approve (llm.05's approval step). The default stays the same, but a rare legitimate case no longer needs a code change. Pair this guard with a recipient **domain** allow-list and a send budget (problem p011): provenance stops an injection from choosing the address, the allow-list limits even a typed address.
