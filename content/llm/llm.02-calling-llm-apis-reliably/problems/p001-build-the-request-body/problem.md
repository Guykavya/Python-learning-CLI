# Build the request body

Chapter sections 1.1 and 1.2. A provider API is just HTTP and JSON. Every call sends a body like this one (the chapter's generic wire format):

```json
{"model": "fake-small", "max_tokens": 50, "temperature": 0.0, "system": "Be brief.",
 "messages": [{"role": "user", "content": "What is a token?"}]}
```

Write `make_body(messages, system=None, model="fake-small", max_tokens=512, temperature=0.0, stream=False)` returning that dict, and **check it before anything is sent**:

- keys `model`, `max_tokens`, `temperature`, `messages` always; `system` only when a non-empty system prompt is given (it is a **top-level field, not a message**); `"stream": True` only when `stream` is true;
- `max_tokens` must be an `int` of at least 1, otherwise `ValueError`;
- `messages` must be a non-empty list whose roles **alternate** `user`, `assistant`, `user`, … **starting with `user`**; a message with role `system` or any other role is an error. Raise `ValueError` with a message that contains the **index** of the first bad message (for example `"message 2: expected role 'user', got 'assistant'"`);
- return a new list of messages (a copy), so later changes by the caller do not change the body.

## Example

```text
make_body([{"role": "user", "content": "hi"}], system="Be brief.", max_tokens=50)
-> {"model": "fake-small", "max_tokens": 50, "temperature": 0.0, "messages": [...], "system": "Be brief."}
```
