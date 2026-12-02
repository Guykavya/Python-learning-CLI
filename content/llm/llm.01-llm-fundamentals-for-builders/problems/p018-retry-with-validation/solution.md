## Approach

The wrapper turns "the model sometimes misbehaves" into a bounded, billed, observable process. Feeding the problem back lets the model correct itself; capping the tries bounds the bill. After the last failure the caller gets `None` and must have a **fallback** (a default, a human, an error).

## Code

```python
def checked_call(llm, messages, validate, tries=3, max_tokens=100):
    msgs, billed = list(messages), 0
    for attempt in range(1, tries + 1):
        reply = llm.complete(msgs, max_tokens=max_tokens)
        billed += reply.usage.input_tokens
        problem = "the reply was cut off (max_tokens)" if reply.stop_reason != "end_turn" else validate(reply)
        if problem is None:
            return reply, attempt, billed
        msgs = msgs + [{"role": "assistant", "content": reply.text},
                       {"role": "user", "content": f"That was invalid: {problem}. Reply with valid JSON only."}]
    return None, tries, billed
```

## Cost

Up to `tries` calls; the input of each call is longer than the previous one.

## Another way

Chapter section 7.4: `130` input tokens billed in the successful example and `120` for the hopeless model. A wrapper that retries three times on every failure can triple the cost of exactly the requests that fail most: log the retry rate, and fix the **prompt** if it is high. Libraries such as `instructor` or provider features for structured output remove most of this loop (later modules).
