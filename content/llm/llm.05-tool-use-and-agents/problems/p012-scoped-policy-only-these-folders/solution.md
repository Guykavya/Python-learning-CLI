## Approach

The order of checks follows the chapter: cheap and certain refusals first (tool, limit), then the paths, and only then the risk, so a person is asked only about actions that are otherwise allowed ("deny by rule what can be denied"). Scope is checked on **resolved** paths with **part-wise** comparison, which closes both the `..` trick and the prefix bug.

## Code

```python
def inside(rel, folder):
    parts = [p for p in rel.replace("\\", "/").split("/") if p not in ("", ".")]
    want = [p for p in folder.replace("\\", "/").split("/") if p not in ("", ".")]
    return bool(want) and parts[: len(want)] == want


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
        except Exception as exc:
            return Decision(DENY, f"blocked: {exc}")
    risk = spec.risk(sandbox, params)
    if risk != "read":
        for rel in rels:
            if not any(inside(rel, f) for f in self.write_folders):
                return Decision(DENY, f"changing {rel!r} is outside the writable folders {list(self.write_folders)}")
    if risk in self.ask_for:
        return Decision(ASK, f"{risk} action needs a person's approval")
    return Decision(ALLOW, risk)
```

## Cost

`O(path arguments × folders × path depth)`: tiny.

## Another way

`Path(rel).is_relative_to(folder)` (Python 3.9+) compares parts too and is a fine replacement for `inside` once the path is resolved and relative. The chapter raises on escapes and lets the loop log them as "blocked"; denying inside the policy, as here, keeps every refusal in one place.
