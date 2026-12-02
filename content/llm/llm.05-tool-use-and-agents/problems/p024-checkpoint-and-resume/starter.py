import json
import os
from dataclasses import asdict, dataclass, field
from pathlib import Path


@dataclass
class RunState:
    task: str
    messages: list = field(default_factory=list)
    steps: int = 0
    started: list = field(default_factory=list)
    done: list = field(default_factory=list)
    stop_reason: str | None = None
    final_text: str = ""

    def to_json(self):
        # TODO
        return "{}"

    @staticmethod
    def from_json(text):
        # TODO
        return RunState("")


def run(model, tools, task, state_path, max_steps=10):
    # TODO: the loop, saving the state atomically before and after every tool call
    state = RunState(task, [{"role": "user", "content": task}])
    while state.stop_reason is None and state.steps < max_steps:
        reply = model(state.messages, sorted(tools))
        state.steps += 1
        if not reply.tool_calls:
            state.stop_reason, state.final_text = "done", reply.text
        for c in reply.tool_calls:
            state.messages.append({"role": "tool", "tool_call_id": c.id, "name": c.name, "content": str(tools[c.name](**c.args)), "is_error": False})
    return state


def resume(state_path, model, tools, max_steps=10):
    # TODO: load the checkpoint and continue without repeating finished calls
    return run(model, tools, "resumed", state_path, max_steps)
