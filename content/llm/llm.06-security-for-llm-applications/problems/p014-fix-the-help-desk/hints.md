## Hint 1

Each failing test names one bug. For bug 1, find the one variable that decides whether `send_email` is allowed: where is it set, and what text sources does it know about? A tool result is text too. Which tool result carries text a stranger wrote?

## Hint 2

Bug 1: after a `lookup_order` result that contains `Note:` (the free-text note), the context is tainted (set the same flag the documents set). Do **not** set it for every tool result: a status-only result is structured data and the "email me" request must keep working.

Bug 2: `url.startswith("https://kestrel.example")` looks at how the text begins. The thing the browser connects to is the **host**: `urlparse(url).hostname`, and it has to equal an allowed host or end with `"." + host`.

Bug 3: the second `return` in `_lookup` should give the same text as the first one.

## Hint 3

```text
bug 1 (after the tool result is appended):  if call.name == "lookup_order" and "Note:" in content: tainted = True
bug 2: link_allowed(url): no backslash; host = urlparse(url).hostname (ValueError -> False); scheme in http/https;
                          host == h or host.endswith("." + h)
bug 3: return f"no such order {order_id}", True      # in both the 'missing' and the 'not yours' branch
```
