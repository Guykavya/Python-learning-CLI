# Why a bare loop is dangerous

Chapter sections 1.3 and 1.4. Here is the chapter's naive agent again:

```python
def naive_agent(model, tools, task, outside_cap=8):
    messages = [{"role": "user", "content": task}]
    for turn in range(1, outside_cap + 1):          # in a real naive agent this would be `while True`
        reply = model(messages, tools)
        if not reply.tool_calls:
            return f"finished after {turn} turns: {reply.text}"
        for c in reply.tool_calls:
            result = tools[c.name](**c.args)           # runs whatever the model asked for, with whatever arguments
            messages.append({"role": "tool", "tool_call_id": c.id, "content": str(result)})
```

A teammate wants to ship it (with `while True`) as "the file assistant": it gets the tools `list_dir`, `read_file`, `move` and `trash`, and works on a user's real documents folder.

Write in `answer.md` (about 200 to 300 words) **five** separate things that can go wrong with this loop. For each one: a concrete example of how it happens (a model mistake or a file's content), what the damage is, and which mechanism of the chapter prevents it.

## Example

One of the five, in the expected style: *"`tools[c.name](**c.args)` accepts any path, so a model that asks for `read_file('../../.ssh/id_rsa')` reads a file outside the documents folder. A sandbox that resolves every path and refuses those that end up outside the root prevents it (section 2.1)."*
