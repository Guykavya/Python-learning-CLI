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
        """The only tools the model is shown: it cannot ask for what it was never told exists."""
        return {name: spec for name, spec in tools.items() if name in self.tool_names}

    def decide(self, spec, params, sandbox, calls_so_far):
        if spec.name not in self.tool_names:
            return Decision(DENY, f"the tool {spec.name!r} is not allowed for this task")
        for name in spec.path_params:
            sandbox.resolve(getattr(params, name))           # an escape raises PathEscape: never trusted
        risk = spec.risk(sandbox, params)
        if risk != "read":                                   # deny by default: a known name is not enough
            return Decision(DENY, f"{risk} actions are not allowed for this task")
        return Decision(ALLOW, risk)
