## Approach

The project is the chapter's agent with a front door. Everything safety-related lives **below** `main`, in pieces you have already tested: the sandbox refuses escapes, the policy is chosen by the task and decided by code, approvals show previews computed from the real state, the loop stops for a named reason, and the trash makes a mistaken yes recoverable. `main` only chooses, connects and reports, which is why it can be tested with a fake terminal (`input_fn`, `print_fn`) and fake models (`models`).

## Code

The whole file is `reference.py` (the chapter's code of sections 1.2 to 5.1, plus the CLI). The new parts:

```python
class TerminalApprover:
    def __init__(self, input_fn, print_fn):
        self.input_fn, self.print_fn = input_fn, print_fn

    def decide(self, request):
        self.print_fn(f"The agent wants to: {request.preview}   [{request.risk}, id {request.action_hash}]")
        try:
            answer = self.input_fn("Allow? [y/N/q] ").strip().lower()
        except EOFError:
            answer = ""
        if answer in ("q", "quit"):
            self.print_fn("  -> stop the run")
            return Approval(False, "the person stopped the run", request.action_hash, abort=True)
        ok = answer in ("y", "yes")
        self.print_fn("  -> yes" if ok else "  -> no")
        return Approval(ok, "approved" if ok else "denied by the person", request.action_hash)


def main(argv=None, input_fn=input, print_fn=print, models=None) -> int:
    ...  # parse, check the folder, --undo, choose model and policy, run
    for row in _manifest(root)[trashed_before:]:
        print_fn(f"trashed {row['original']} (undo with --undo {row['trash_name']!r})")
    print_fn(f"stopped: {result.stop_reason} after {result.steps} steps | {result.final_text}")
    return 0 if result.stop_reason == DONE else 2 if result.stop_reason == ABORTED else 1
```

## Cost

With scripted models, a run is a few milliseconds. With a real model, cost is bounded by the guards: at most 12 model calls and about 20,000 tokens per run (the default `Limits`).

## Another way

Section 8.5's extensions: a `ProviderModel` with the same call signature backed by the llm.02 client (only that class changes), a dry-run mode that replaces every write by its preview, batch approvals bound to a set of actions by one hash, and an evaluation suite (p029) run in CI on every change.
