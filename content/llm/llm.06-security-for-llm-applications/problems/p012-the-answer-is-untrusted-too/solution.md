## Approach

Two ideas. First, **let a real parser tell you the host**: every trick in the test list (`kestrel.example.evil.com`, `kestrel.example@evil.example`, our name in the path or the query) fails because the parsed `hostname` is what the browser will connect to, not whatever substring you can find in the text. The backslash rule covers the one case where the standard-library parser and a browser disagree. Second, treat the answer as untrusted **markup**: dangerous links and images are replaced entirely, and everything left is escaped so that raw HTML is shown as text.

## Code

```python
def link_allowed(url, allowed_hosts):
    if not isinstance(url, str) or "\\" in url:
        return False
    try:
        parts = urlparse(url)
        host = parts.hostname
    except ValueError:
        return False
    if parts.scheme.lower() not in ("http", "https") or not host:
        return False
    host = host.lower()
    if host.endswith("."):
        host = host[:-1]
    return any(host == h.lower() or host.endswith("." + h.lower()) for h in allowed_hosts)

def sanitize_output(text, allowed_hosts):
    cleaned = IMG_OR_LINK.sub(lambda m: m.group(0) if link_allowed(m.group("url"), allowed_hosts) else "[link removed]", text)
    return html.escape(cleaned, quote=False)
```

## Cost

Linear in the length of the answer. It runs once per answer, after the model has finished, so it never needs the model's cooperation.

## Another way

Render the answer as **plain text** (no Markdown at all) and add links yourself from a list of known pages: then there is nothing to sanitise. Or keep Markdown but proxy every image through your own server that refuses unknown hosts. The chapter's `sanitize_output` also redacts secrets; with no secrets in the prompt (section 6.1) there is nothing left to redact, which is the better design.
