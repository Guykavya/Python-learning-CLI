from dataclasses import dataclass

TIDY_TOOLS = frozenset({"list_dir", "read_file", "search", "make_dir", "move", "trash"})


@dataclass(frozen=True)
class Approval:
    approved: bool
    reason: str = ""
    action_hash: str = ""
    abort: bool = False


class GuardedApprover:
    """Stands between the agent and the person: some requests are refused by rule, without bothering anyone."""

    def __init__(self, person, sandbox):
        self.person, self.sandbox = person, sandbox

    def decide(self, request):
        if request.tool == "trash" and self.sandbox.resolve(request.args["path"]).is_dir():
            return Approval(False, "folders are never trashed by this agent", request.action_hash)
        return self.person.decide(request)


def build_guarded_agent(agent_cls, policy_cls, model, sandbox, approver, clock):
    policy = policy_cls(TIDY_TOOLS, read_prefixes=("",), write_prefixes=("inbox", "archive"),
                        max_calls={"move": 30, "trash": 3}, ask_for=frozenset({"destructive"}))
    return agent_cls(model, sandbox, policy, GuardedApprover(approver, sandbox), clock=clock)
