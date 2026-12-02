from dataclasses import dataclass, field

ALLOW, DENY, ASK = "allow", "deny", "ask"


@dataclass(frozen=True)
class Decision:
    kind: str
    reason: str = ""


def inside(rel, folder):
    # TODO: compare path parts
    return rel.startswith(folder)


@dataclass(frozen=True)
class Policy:
    tool_names: frozenset
    write_folders: tuple = ()
    max_calls: dict = field(default_factory=dict)
    ask_for: frozenset = frozenset({"destructive"})

    @staticmethod
    def organise(folders=("inbox", "archive", "notes"), max_calls=None):
        return Policy(frozenset({"list_dir", "read_file", "search", "make_dir", "move", "write_file"}), tuple(folders),
                      dict(max_calls) if max_calls is not None else {"move": 30, "write_file": 10})

    def decide(self, spec, params, sandbox, calls_so_far):
        # TODO: tool, then limit, then paths (escape and scope), then risk
        if spec.name not in self.tool_names:
            return Decision(DENY, f"the tool {spec.name!r} is not allowed for this task")
        return Decision(ALLOW, spec.risk(sandbox, params))
