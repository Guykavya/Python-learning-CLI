## Approach

Two layers of least privilege: the model is **shown** only the allowed tools, and every call is **checked** again by code, so a model that invents a tool name or is told about a tool by a hostile document still gets "deny". The risk check makes the policy robust to a mislabelled tool: allow only what is positively known to be a read.

## Code

```python
@dataclass(frozen=True)
class Policy:
    tool_names: frozenset

    @staticmethod
    def read_only():
        return Policy(frozenset({"list_dir", "read_file", "search"}))

    def allowed_tools(self, tools):
        return {name: spec for name, spec in tools.items() if name in self.tool_names}

    def decide(self, spec, params, sandbox, calls_so_far):
        if spec.name not in self.tool_names:
            return Decision(DENY, f"the tool {spec.name!r} is not allowed for this task")
        for name in spec.path_params:
            sandbox.resolve(getattr(params, name))
        risk = spec.risk(sandbox, params)
        if risk != "read":
            return Decision(DENY, f"{risk} actions are not allowed for this task")
        return Decision(ALLOW, risk)
```

## Cost

`O(number of path arguments)` per call.

## Another way

The chapter's `Policy` is one general class with fields (allowed tools, readable and writable folders, call limits, risks that ask); `read_only()` is just one setting of it, with no writable folders. Problem p012 builds the scoped version.
