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
