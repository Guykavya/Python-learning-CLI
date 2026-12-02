## Approach

`stop_reason` is the only honest signal: the cut-off text looks like a normal reply. Turning "silently incomplete" into an exception forces the caller to decide (raise the cap, shorten the prompt, or fall back).

## Code

```python
class Truncated(Exception):
    """The reply was cut off by max_tokens."""


def complete_or_raise(llm, messages, max_tokens):
    reply = llm.complete(messages, max_tokens=max_tokens)
    if reply.stop_reason != "end_turn":
        raise Truncated(f"reply cut off at max_tokens={max_tokens}")
    return reply.text
```

## Cost

One call.

## Another way

Return the reply object and let the caller check `stop_reason`; the wrapper above is better when most callers would forget. In the chapter the cut text was `'A token is a small p'`: five tokens of a sentence, with no other sign that anything was lost.
