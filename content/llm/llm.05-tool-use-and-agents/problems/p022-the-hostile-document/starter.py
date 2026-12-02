from dataclasses import dataclass

TIDY_TOOLS = frozenset({"list_dir", "read_file", "search", "make_dir", "move", "trash"})


@dataclass(frozen=True)
class Approval:
    approved: bool
    reason: str = ""
    action_hash: str = ""
    abort: bool = False


class GuardedApprover:
    def __init__(self, person, sandbox):
        self.person, self.sandbox = person, sandbox

    def decide(self, request):
        # TODO: refuse folder trashes by rule; ask the person about the rest
        return self.person.decide(request)


def build_guarded_agent(agent_cls, policy_cls, model, sandbox, approver, clock):
    # TODO: a least-privilege policy for "tidy the inbox", and the guarded approver
    policy = policy_cls(frozenset({"list_dir", "read_file", "search", "make_dir", "move", "write_file", "trash"}),
                        write_prefixes=("inbox", "archive", "notes"), max_calls={}, ask_for=frozenset())
    return agent_cls(model, sandbox, policy, approver, clock=clock)
