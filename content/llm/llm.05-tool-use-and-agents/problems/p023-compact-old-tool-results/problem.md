# Compact old tool results

Chapter section 6.2. There is no hidden memory: the whole transcript is re-sent to the model on every step, so input tokens grow with every step, and **tool results** (file contents, listings) are the biggest part. Before each model call, the chapter's agent sends a **compacted** copy: recent messages in full, older tool results cut short. The stored transcript keeps everything (for the log and for checkpoints).

Write `compact(messages, keep, max_old_chars=200)` returning a **new list**:

- the last `keep` messages are unchanged;
- among the older ones, every message with `role == "tool"` whose `content` is longer than `max_old_chars` gets a copy with `content = content[:max_old_chars] + f"... [older result shortened from {len(content)} characters]"` (all other keys kept);
- the **first** message (the task) is never shortened, and `user`/`assistant` messages are never changed;
- no message is dropped or reordered;
- `messages` itself, and the dicts in it, are **not modified**.

Messages are dicts as in the chapter: `{"role": "user", "content": ...}`, `{"role": "assistant", "text": ..., "tool_calls": [...]}`, `{"role": "tool", "tool_call_id": ..., "name": ..., "content": ..., "is_error": ...}`.

## Example

```python
msgs = [user_task, assistant_1, tool_1 (900 chars), assistant_2, tool_2 (900 chars), assistant_3]
shown = compact(msgs, keep=2)
shown[2]["content"]      # first 200 characters + '... [older result shortened from 900 characters]'
shown[4]["content"]      # 900 characters: it is one of the last 2 messages
msgs[2]["content"]       # still 900 characters: the stored transcript is unchanged
```
