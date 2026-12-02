from dataclasses import dataclass

ALLOW, DENY, ASK = "allow", "deny", "ask"


@dataclass(frozen=True)
class Decision:
    kind: str
    reason: str = ""


@dataclass(frozen=True)
class Policy:
    tool_names: frozenset

    @staticmethod
    def read_only():
        return Policy(frozenset({"list_dir", "read_file", "search"}))

    def allowed_tools(self, tools):
        # TODO: only the tools this policy allows
        return dict(tools)

    def decide(self, spec, params, sandbox, calls_so_far):
        # TODO: deny by default
        return Decision(ALLOW, "ok")
