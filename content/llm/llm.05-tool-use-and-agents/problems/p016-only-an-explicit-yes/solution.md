## Approach

An allow-list of answers, everything else is no. The terminal is injected (`input_fn`, `print_fn`), which makes the approver testable and lets the same class run in a CLI, a test or a chat front end. Raising `UserAborted` makes "stop" impossible to ignore: a loop that forgot to check a flag would still stop.

## Code

```python
class InteractiveApprover:
    def __init__(self, input_fn=input, print_fn=print):
        self.input_fn, self.print_fn = input_fn, print_fn

    def decide(self, request):
        self.print_fn(f"The agent wants to: {request.preview}   [{request.risk}, id {request.action_hash}]")
        try:
            answer = self.input_fn("Allow? [y/N/q] ")
        except EOFError:
            self.print_fn("  -> no (no answer)")
            return Approval(False, "no answer", request.action_hash)
        answer = answer.strip().lower()
        if answer in STOP:
            self.print_fn("  -> stop the run")
            raise UserAborted("the person stopped the run")
        if answer in YES:
            self.print_fn("  -> yes")
            return Approval(True, "approved", request.action_hash)
        self.print_fn("  -> no")
        return Approval(False, "denied by the person", request.action_hash)
```

## Cost

One prompt per request.

## Another way

The chapter returns `Approval(abort=True)` instead of raising, and the loop checks the flag. Both work; the flag keeps control flow explicit, the exception is harder to forget. For truly irreversible actions, require the person to type a confirmation word (for example the file name) instead of `y`.
