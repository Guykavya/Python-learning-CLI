# Count the input tokens of a conversation

Chapter section 1.3. What the provider bills (and what must fit in the context window) is not just the text: each message carries a few extra tokens for its role and separators. In the chapter that framing is **4 tokens per message**, and **4 more for the system prompt** when there is one.

Write `count_input(messages, system=None, counter=estimate_tokens)`, and `estimate_tokens(text)` itself (`ceil(len(text) / 4)`, and `0` for an empty text):

- `messages` is a list of `{"role": ..., "content": ...}`; the total is `Σ (counter(content) + 4)`;
- a system prompt, if it is not `None` and not empty, adds `counter(system) + 4`; an empty or missing system prompt adds nothing;
- `counter` is a function `text -> int`, injected so the same code can use a better tokenizer later.

## Example

```text
messages = [{"role": "user", "content": "Hello there!"}]   # 12 characters = 3 tokens + 4 = 7
system = "Be brief."                                       # 9 characters = 3 tokens + 4 = 7
count_input(messages, system) = 14
```
