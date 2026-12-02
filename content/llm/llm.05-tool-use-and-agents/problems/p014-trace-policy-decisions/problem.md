# Trace policy decisions

Chapter section 3.2. Eight tool calls are checked by the chapter's `Policy.cleanup()` against the chapter's practice folder (`make_workspace`: `inbox/` with `todo.txt` and `todo (copy).txt`, `notes/` with `ideas.txt` and `diary.txt`, and a secret file **next to** the root). Each call comes with `calls_so_far`, the number of calls of each tool already executed in the run.

Hand-trace the program and write **every line it prints**, in order, in `answer.txt`. The program runs in the folder where the chapter wrote its modules (`sandbox.py`, `tools.py`, `policy.py`, `workspace.py`).

```python
import tempfile
from pathlib import Path

from policy import Policy
from sandbox import Sandbox, SandboxError
from tools import default_tools, validate_args
from workspace import make_workspace

sb = Sandbox(make_workspace(Path(tempfile.mkdtemp()) / "ws"))
tools = default_tools()
policy = Policy.cleanup()                     # tools: all 7; write folders: inbox, archive, notes; limits: move 30, write_file 10, trash 5
calls = [
    ("read_file", {"path": "notes/ideas.txt"}, {}),
    ("move", {"src": "inbox/todo.txt", "dst": "archive/todo.txt"}, {}),
    ("write_file", {"path": "notes/new.txt", "content": "hi"}, {}),
    ("write_file", {"path": "notes/ideas.txt", "content": "hi"}, {}),
    ("trash", {"path": "inbox/todo (copy).txt"}, {"trash": 4}),
    ("trash", {"path": "private/x.txt"}, {"trash": 5}),
    ("make_dir", {"path": "notes2"}, {}),
    ("read_file", {"path": "notes/../../outside_secret.txt"}, {}),
]
for i, (tool, args, so_far) in enumerate(calls, start=1):
    spec = tools[tool]
    try:
        d = policy.decide(spec, validate_args(spec, args), sb, so_far)
        print(f"{i}. {tool:<10} {d.kind:<5} {d.reason}")
    except SandboxError as e:
        print(f"{i}. {tool:<10} raised {type(e).__name__}: {e}")
```

Here is the part of the chapter's `policy.py` you need (the full file is in section 3.2):

```python
@staticmethod
def cleanup(folders=("inbox", "archive", "notes")) -> "Policy":
    return Policy(frozenset({"list_dir", "read_file", "search", "make_dir", "move", "write_file", "trash"}), write_prefixes=tuple(folders),
                  max_calls={"move": 30, "write_file": 10, "trash": 5})          # read_prefixes=("",): read anywhere; ask_for={"destructive"}

def decide(self, spec, params, sandbox, calls_so_far):
    if spec.name not in self.allowed_tools:
        return Decision(DENY, f"the tool {spec.name!r} is not allowed for this task")
    limit = self.max_calls.get(spec.name)
    if limit is not None and calls_so_far.get(spec.name, 0) >= limit:
        return Decision(DENY, f"the limit of {limit} {spec.name} calls per run is used up")
    risk = spec.risk(sandbox, params)
    for name in spec.path_params:
        rel = sandbox.rel(sandbox.resolve(getattr(params, name)))          # also rejects escapes
        if risk == READ and not self._inside(rel, self.read_prefixes):
            return Decision(DENY, f"reading {rel!r} is outside the readable folders")
        if risk != READ and not self._inside(rel, self.write_prefixes):
            return Decision(DENY, f"changing {rel!r} is outside the writable folders {list(self.write_prefixes)}")
    if risk in self.ask_for:
        return Decision(ASK, f"{risk} action needs a person's approval")
    return Decision(ALLOW, risk)
```

Risks of the tools (section 2.2): `read_file` is `read`; `move` and `make_dir` are `write`; `trash` is always `destructive`; `write_file` is `destructive` when the file **exists**, else `write`. `_inside` compares path **parts**. An escaping path makes `sandbox.resolve` raise `PathEscape` (a `SandboxError`) with the message `path '<rel>' is outside the allowed folder`.

## Example

The first call reads a note inside the folder; nothing stops it and `read` is not in `ask_for`, so the line is `1. read_file  allow read` (the tool name is padded to 10 characters, the kind to 5).

## After you answer

Call 6 trashes a path outside the working folders **and** is over the limit. Which reason wins, and why does the order of checks matter for what the model is told?
