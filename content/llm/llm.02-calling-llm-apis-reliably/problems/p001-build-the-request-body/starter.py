def make_body(messages, system=None, model="fake-small", max_tokens=512, temperature=0.0, stream=False):
    return {"model": model, "max_tokens": max_tokens, "messages": messages}
