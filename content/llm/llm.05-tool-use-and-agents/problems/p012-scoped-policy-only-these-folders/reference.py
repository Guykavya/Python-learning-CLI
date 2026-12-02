from dataclasses import dataclass, field

ALLOW, DENY, ASK = "allow", "deny", "ask"


@dataclass(frozen=True)
class Decision:
    kind: str
    reason: str = ""


def inside(rel, folder):
    """Is the root-relative path `rel` the folder itself or inside it? Compares path PARTS, never string prefixes."""
    parts = [p for p in rel.replace("\\", "/").split("/") if p not in ("", ".")]
    want = [p for p in folder.replace("\\", "/").split("/") if p not in ("", ".")]
    return bool(want) and parts[: len(want)] == want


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
        if spec.name not in self.tool_names:
            return Decision(DENY, f"the tool {spec.name!r} is not allowed for this task")
        limit = self.max_calls.get(spec.name)
        if limit is not None and calls_so_far.get(spec.name, 0) >= limit:
            return Decision(DENY, f"the limit of {limit} {spec.name} calls per run is used up")
        rels = []
        for name in spec.path_params:
            try:
                rels.append(sandbox.rel(sandbox.resolve(getattr(params, name))))
            except Exception as exc:                        # an escape is denied, never trusted
                return Decision(DENY, f"blocked: {exc}")
        risk = spec.risk(sandbox, params)
        if risk != "read":
            for rel in rels:
                if not any(inside(rel, f) for f in self.write_folders):
                    return Decision(DENY, f"changing {rel!r} is outside the writable folders {list(self.write_folders)}")
        if risk in self.ask_for:
            return Decision(ASK, f"{risk} action needs a person's approval")
        return Decision(ALLOW, risk)
