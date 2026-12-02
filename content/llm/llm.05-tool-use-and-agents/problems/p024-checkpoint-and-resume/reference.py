import json
import os
from dataclasses import asdict, dataclass, field
from pathlib import Path


@dataclass
class RunState:
    task: str
    messages: list = field(default_factory=list)
    steps: int = 0
    started: list = field(default_factory=list)     # call ids whose tool was about to run (journal, written BEFORE)
    done: list = field(default_factory=list)        # call ids whose result is in the transcript (written AFTER)
    stop_reason: str | None = None
    final_text: str = ""

    def to_json(self):
        return json.dumps(asdict(self))

    @staticmethod
    def from_json(text):
        return RunState(**json.loads(text))


def save(state, path):
    path = Path(path)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(state.to_json(), encoding="utf-8")
    os.replace(tmp, path)                            # atomic: the old checkpoint or the new one, never half


def _finish_pending(state, tools, path):
    """Answer every call of the last assistant message that has no result yet. Never re-run a call that was started."""
    last = max((i for i, m in enumerate(state.messages) if m["role"] == "assistant"), default=None)
    if last is None:
        return
    answered = {m["tool_call_id"] for m in state.messages[last + 1:] if m["role"] == "tool"}
    for c in state.messages[last]["tool_calls"]:
        if c["id"] in answered:
            continue
        if c["id"] in state.started:                 # it may or may not have run before the crash: do not guess, do not repeat
            content, is_error = "interrupted: this call may or may not have run; it was not retried. Check the state before asking again.", True
        else:
            state.started.append(c["id"])
            save(state, path)                        # journal first ...
            tool = tools.get(c["name"])
            if tool is None:
                content, is_error = f"unknown tool {c['name']!r}", True
            else:
                try:
                    content, is_error = str(tool(**c["args"])), False
                except Exception:
                    content, is_error = "error: the tool failed", True
        state.done.append(c["id"])
        state.messages.append({"role": "tool", "tool_call_id": c["id"], "name": c["name"], "content": content, "is_error": is_error})
        save(state, path)                            # ... then mark it done


def _loop(state, model, tools, path, max_steps):
    _finish_pending(state, tools, path)
    while state.stop_reason is None:
        if state.steps >= max_steps:
            state.stop_reason = "max_steps"
            break
        reply = model(state.messages, sorted(tools))
        state.steps += 1
        state.messages.append({"role": "assistant", "text": reply.text,
                               "tool_calls": [{"id": c.id, "name": c.name, "args": c.args} for c in reply.tool_calls]})
        if not reply.tool_calls:
            state.stop_reason, state.final_text = "done", reply.text
            break
        save(state, path)
        _finish_pending(state, tools, path)
    save(state, path)
    return state


def run(model, tools, task, state_path, max_steps=10):
    state = RunState(task, [{"role": "user", "content": task}])
    save(state, state_path)
    return _loop(state, model, tools, state_path, max_steps)


def resume(state_path, model, tools, max_steps=10):
    state = RunState.from_json(Path(state_path).read_text(encoding="utf-8"))
    if state.stop_reason is not None:
        return state
    return _loop(state, model, tools, state_path, max_steps)
