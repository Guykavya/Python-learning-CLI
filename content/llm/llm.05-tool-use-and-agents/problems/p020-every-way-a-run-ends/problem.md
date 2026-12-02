# Every way a run ends

Chapter sections 5.1 to 5.3. Six scripted models run under the chapter's `Agent`, each with limits chosen so that a **different** guard ends the run. For each run the program prints the stop reason, the number of model calls (`steps`), how many tool calls were really **executed**, and the virtual time at the end.

Hand-trace the program and write **every line it prints**, in order, in `answer.txt`. It runs in the folder where the chapter wrote its modules.

```python
import tempfile
from pathlib import Path

import scenarios as S
from agent import Agent, Limits
from approval import ScriptedApprover
from policy import Policy
from sandbox import Sandbox
from workspace import make_workspace

class Clock:
    def __init__(self): self.now = 0.0
    def time(self): return self.now
    def sleep(self, s): self.now += s


base = Path(tempfile.mkdtemp())
runs = [
    ("good run", S.organise_model(), Policy.organise(), ScriptedApprover(), Limits()),
    ("looping", S.looping_model(), Policy.organise(), ScriptedApprover(), Limits(max_repeats=2)),
    ("endless", S.endless_model(), Policy.organise(), ScriptedApprover(), Limits(max_steps=5)),
    ("stubborn", S.stubborn_model(), Policy.organise(), ScriptedApprover(), Limits(max_consecutive_errors=2)),
    ("slow", S.slow_model(25), Policy.organise(), ScriptedApprover(), Limits(deadline_s=60, max_repeats=99)),
    ("user aborts", S.cleanup_model(), Policy.cleanup(), ScriptedApprover([True, "abort"]), Limits()),
]
for name, model, policy, approver, limits in runs:
    clock = Clock()
    r = Agent(model, Sandbox(make_workspace(base / name)), policy, approver, limits=limits, clock=clock).run(name)
    executed = sum(1 for e in r.events if e["event"] == "executed")
    print(f"{name:<12} {r.stop_reason:<16} steps={r.steps} executed={executed} t={clock.time():.0f}")
```

What you need from the chapter (sections 5.1 and 5.2):

- The default `Limits()`: `max_steps=12`, `max_tokens=20_000`, `deadline_s=60.0`, `max_consecutive_errors=3`, `max_repeats=3`, `max_calls_per_reply=4`. None of these runs comes near the token budget.
- Before **every** model call the loop checks, in order: steps, deadline, tokens, consecutive errors. After a call it does `clock.sleep(reply.latency_s)`.
- In `_handle`: an identical request (same tool, same arguments) is counted **after** validation; the `max_repeats`-th one stops the run with `loop_detected` **without** running. A step where every call failed counts as one consecutive error; any success resets the count to 0. An approval answered `"abort"` stops the run with `aborted_by_user`.
- The models (section 5.1, `scenarios.py`): `organise_model` = list_dir, make_dir, **two moves in one reply**, answer. `looping_model` = `list_dir inbox` forever. `endless_model` = `search` with a new text every time, forever. `stubborn_model` = `move` with an integer `dst` forever (never validates). `slow_model(25)` = `search x` forever, each reply taking 25 virtual seconds. `cleanup_model` = read todo.txt, read todo (copy).txt, trash the copy, trash `notes`, answer.
- `executed` counts the tool calls that really ran (the `"executed"` events).

## Example

The good run is the chapter's section 5.2: four model calls, and the four tool calls (list, make_dir and two moves) all run, so the first line is `good run     done             steps=4 executed=4 t=0`.

## After you answer

For each of the six runs, name the guard that ended it and one misbehaviour it would **not** catch (section 5.6).
