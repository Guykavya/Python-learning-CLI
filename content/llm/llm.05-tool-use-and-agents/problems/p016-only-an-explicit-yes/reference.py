from dataclasses import dataclass

YES = {"y", "yes"}
STOP = {"q", "quit"}


@dataclass(frozen=True)
class Approval:
    approved: bool
    reason: str = ""
    action_hash: str = ""


class UserAborted(Exception):
    """The person wants the whole run to stop, not only this action."""


class InteractiveApprover:
    def __init__(self, input_fn=input, print_fn=print):
        self.input_fn, self.print_fn = input_fn, print_fn

    def decide(self, request):
        self.print_fn(f"The agent wants to: {request.preview}   [{request.risk}, id {request.action_hash}]")
        try:
            answer = self.input_fn("Allow? [y/N/q] ")
        except EOFError:                          # closed input (a pipe, Ctrl+D): no answer is NO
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
