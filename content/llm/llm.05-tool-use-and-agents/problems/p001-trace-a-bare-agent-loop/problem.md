# Trace a bare agent loop

Chapter sections 1.1 to 1.3. An agent is a loop: the model looks at the messages, asks for a tool (or answers), your code runs the tool and appends the result. Below is the chapter's `naive_agent` with one `print` added after each turn, and a cut-down `ScriptedModel` whose three replies are written in advance: list a folder, read a file, answer.

Hand-trace the program and write **every line it prints**, in order, in `answer.txt`.

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class ToolCall:
    id: str
    name: str
    args: dict


@dataclass(frozen=True)
class ModelReply:
    text: str = ""
    tool_calls: tuple = ()


class ScriptedModel:
    """Replies written in advance, one per call (a cut-down version of the chapter's ScriptedModel)."""
    def __init__(self, steps):
        self.steps, self.i = steps, 0

    def __call__(self, messages, tools):
        reply = self.steps[self.i]
        self.i += 1
        return reply


def show(messages):
    for m in messages:
        print(f"   {m['role']:<5} {' '.join(str(m['content']).split()[:3])}")


def naive_agent(model, tools, task, outside_cap=8):
    messages = [{"role": "user", "content": task}]
    for turn in range(1, outside_cap + 1):
        reply = model(messages, tools)
        if not reply.tool_calls:
            print(f"turn {turn}: text, {len(messages)} messages")
            return f"finished after {turn} turns: {reply.text}"
        for c in reply.tool_calls:
            result = tools[c.name](**c.args)
            messages.append({"role": "tool", "tool_call_id": c.id, "content": str(result)})
        print(f"turn {turn}: ran {c.name}, {len(messages)} messages")
        show(messages)
    return "STILL RUNNING"


files = {"inbox": ["todo.txt", "recipe.txt"], "inbox/todo.txt": "buy tent pegs\ncall Sam"}
tools = {"list_dir": lambda path: files[path], "read_file": lambda path: files[path]}
model = ScriptedModel([
    ModelReply(tool_calls=(ToolCall("call_1", "list_dir", {"path": "inbox"}),)),
    ModelReply(tool_calls=(ToolCall("call_2", "read_file", {"path": "inbox/todo.txt"}),)),
    ModelReply(text="Buy tent pegs and call Sam."),
])
print(naive_agent(model, tools, "What is on my todo list?"))
```

`show` prints each message's role (padded to 5 characters) and the **first three words** of its content: `str(...)` of the content, split on whitespace, the first three pieces joined by one space.

## Example

The very first message is the task, so every `show` starts with the line `   user  What is on` (three spaces, `user`, padding to 5 characters, one space, three words).

## After you answer

1. Look at the messages after turn 2. Which role never appears in the list? What does that mean for the model at turn 3: does it see what it asked for earlier?
2. What stops this loop? What would happen with a model that keeps asking for `list_dir`?
