## Approach

A request that the provider will reject costs a round trip (and, with retries, several). Validate the shape locally with messages that point at the exact problem, then build a fresh dict. The system prompt is a separate field in this API: it is the developer's channel, not a turn of the conversation.

## Code

```python
def make_body(messages, system=None, model="fake-small", max_tokens=512, temperature=0.0, stream=False):
    if not isinstance(max_tokens, int) or isinstance(max_tokens, bool) or max_tokens < 1:
        raise ValueError(f"max_tokens must be a positive integer, got {max_tokens!r}")
    if not isinstance(messages, list) or not messages:
        raise ValueError("messages must be a non-empty list")
    for i, m in enumerate(messages):
        expected = "user" if i % 2 == 0 else "assistant"
        if m.get("role") != expected:
            raise ValueError(f"message {i}: expected role {expected!r}, got {m.get('role')!r}")
    body = {"model": model, "max_tokens": max_tokens, "temperature": temperature, "messages": [dict(m) for m in messages]}
    if system:
        body["system"] = system
    if stream:
        body["stream"] = True
    return body
```

## Cost

`O(number of messages)`.

## Another way

Use Pydantic models for the request (problem p019 does this for the output); provider SDKs do it for you. Field names differ between providers, which is why the chapter keeps them in one function.
