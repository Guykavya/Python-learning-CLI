from dataclasses import dataclass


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
        # TODO: show the preview, read one answer, only an explicit yes approves
        answer = self.input_fn("Allow? [y/N/q] ")
        return Approval(answer.lower() != "n", "", request.action_hash)
